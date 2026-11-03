"""Frozen 1,215,299-parameter ConfidenceEditor architecture. Inference only."""
import math
import torch
from torch import nn
from torch.nn import functional as F

class EvidenceReader(nn.Module):

    def __init__(self):
        super().__init__()
        self.encode = nn.Sequential(nn.Linear(109, 96), nn.GELU(), nn.Linear(96, 64), nn.GELU())
        self.prompt = nn.Linear(128, 64, bias=False)
        self.query = nn.Sequential(nn.Linear(128, 64), nn.GELU())
        self.read = nn.MultiheadAttention(64, 4, batch_first=True)
        self.evidence = nn.Sequential(nn.Linear(67, 64), nn.GELU(), nn.Linear(64, 64))
        self.relation_input = nn.Sequential(nn.Linear(124, 64), nn.GELU(), nn.Linear(64, 64, bias=False))
        for (name, n) in [('context', 67), ('relation', 60)]:
            self.register_buffer(name + '_mean', torch.zeros(n))
            self.register_buffer(name + '_std', torch.ones(n))

    def forward(self, x, context, context_valid, prompt):
        h = self.encode(x)
        p = self.prompt(prompt)
        query = self.query(torch.cat([h, p], -1))[:, None]
        ev = self.evidence[0]((context[..., :67] - self.context_mean) / self.context_std)
        extra = self.relation_input(torch.cat([(context[..., 67:] - self.relation_mean) / self.relation_std, p[:, None].expand(-1, 7, -1)], -1))
        ev = self.evidence[2](F.gelu(ev + extra))
        mask = context_valid.clone()
        mask[~mask.any(1), 3] = True
        (read, _) = self.read(query, ev, ev, key_padding_mask=~mask, need_weights=False)
        return torch.cat([h, read[:, 0]], -1)

class ConfidenceEditor(nn.Module):

    def __init__(self, text_dim=384, context_scale=0.25):
        super().__init__()
        self.audio = nn.Linear(276, 128)
        self.identity = nn.Linear(256, 128)
        self.missing = nn.Parameter(torch.zeros(128))
        self.state = nn.Linear(6, 128)
        self.semantic = nn.Linear(2 * text_dim + 4, 128)
        self.condition = nn.Sequential(nn.Linear(384, 256), nn.GELU(), nn.Linear(256, 256))
        self.position = nn.Parameter(torch.randn(1, 1, 16, 128) * 0.02)

        def layer():
            return nn.TransformerEncoderLayer(128, 4, 512, dropout=0.1, batch_first=True, norm_first=True, activation='gelu')
        self.time_layers = nn.ModuleList([layer(), layer()])
        self.candidate_layers = nn.ModuleList([layer(), layer()])
        self.output = nn.Sequential(nn.LayerNorm(128), nn.Linear(128, 3))
        self.reader = EvidenceReader()
        self.register_buffer('feature_mean', torch.zeros(109))
        self.register_buffer('feature_std', torch.ones(109))
        self.evidence_input = nn.Linear(128, 128, bias=False)
        nn.init.zeros_(self.evidence_input.weight)
        nn.init.zeros_(self.reader.relation_input[2].weight)
        nn.init.zeros_(self.output[-1].weight)
        nn.init.zeros_(self.output[-1].bias)
        with torch.no_grad():
            self.output[-1].bias[0] = 1.0
        self.group_windows = 3
        self.context_scale = context_scale
        assert sum((p.numel() for p in self.parameters())) == 1215299

    def forward(self, b, use_prompt=True):
        active = b['draft']
        valid = b['candidate_mask']
        (B, K, T) = active.shape
        audio = self.audio(torch.cat([F.layer_norm(b['h_temporal'], (256,)), b['count_probs'] * 4, b['composition_affinity']], -1))
        identity = self.identity(F.normalize(b['prototype_vectors'], dim=-1))
        identity = torch.where(b['prototype_present'][..., None], identity, self.missing)
        scalar = torch.stack([b['primary_similarity'], b['secondary_similarity'], b['secondary_rank'] / 3, b['prototype_present'].float(), valid.float()], -1)
        state_input = torch.cat([active[..., None].float(), scalar[:, :, None].expand(-1, -1, T, -1)], -1)
        state_input = torch.cat([state_input[..., :-1], b['primary_probability'][..., None]], -1)
        state = self.state(state_input)
        semantic = self.semantic(b['semantic_raw'] if use_prompt else torch.zeros_like(b['semantic_raw']))
        ident = identity[:, :, None].expand(-1, -1, T, -1)
        sem = semantic[:, None].expand(-1, K, -1, -1)
        (scale, shift) = self.condition(torch.cat([ident, state, sem], -1)).chunk(2, -1)
        x = audio[:, None] * (1 + 0.1 * torch.tanh(scale)) + shift + ident + state + self.position
        rowvalid = valid[:, :, None].expand(-1, -1, T).reshape(-1)
        evidence = torch.zeros(B * K * T, 128, device=x.device, dtype=x.dtype)
        features = (b['X'].float() - self.feature_mean) / self.feature_std
        p = F.layer_norm(sem, (128,)).reshape(-1, 128)
        read = self.reader(features.reshape(-1, 109)[rowvalid], b['context'].float().reshape(-1, 7, 127)[rowvalid], b['context_valid'].reshape(-1, 7)[rowvalid], p[rowvalid])
        evidence[rowvalid] = self.evidence_input(read).to(evidence.dtype)
        x = x + evidence.reshape(B, K, T, 128)
        x = x.masked_fill(~valid[:, :, None, None], 0)
        for (temporal, cross) in zip(self.time_layers, self.candidate_layers):
            assert B % 3 == 0
            group_valid = valid.reshape(B // 3, 3, K)
            assert torch.equal(group_valid[:, 0], group_valid[:, 1]) and torch.equal(group_valid[:, 1], group_valid[:, 2])
            joined = x.reshape(B // 3, 3, K, T, 128).permute(0, 2, 1, 3, 4).reshape(B // 3 * K, 3 * T, 128)
            if self.context_scale == 1.0:
                joined = temporal(joined)
            else:
                mask = joined.new_full((3 * T, 3 * T), math.log(self.context_scale))
                for j in range(3):
                    mask[j * T:(j + 1) * T, j * T:(j + 1) * T] = 0
                fast = torch.backends.mha.get_fastpath_enabled()
                try:
                    torch.backends.mha.set_fastpath_enabled(False)
                    joined = temporal(joined, src_mask=mask)
                finally:
                    torch.backends.mha.set_fastpath_enabled(fast)
            x = joined.reshape(B // 3, K, 3, T, 128).permute(0, 2, 1, 3, 4).reshape(B, K, T, 128)
            y = x.permute(0, 2, 1, 3).reshape(B * T, K, 128)
            mask = valid[:, None].expand(-1, T, -1).reshape(B * T, K)
            z = torch.zeros_like(y)
            nonempty = mask.any(-1)
            z[nonempty] = cross(y[nonempty], src_key_padding_mask=~mask[nonempty])
            x = z.reshape(B, T, K, 128).permute(0, 2, 1, 3).masked_fill(~valid[:, :, None, None], 0)
        logits = self.output(x).float()
        active_score = torch.where(active, logits[..., 0], logits[..., 1])
        inactive_score = torch.where(active, logits[..., 2], logits[..., 0])
        margin = active_score - inactive_score
        margin = torch.where(b['editable'], margin, torch.where(active, 10000.0, -10000.0))
        return (margin.masked_fill(~valid[:, :, None], -10000.0), logits)
