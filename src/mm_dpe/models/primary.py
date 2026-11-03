"""MSDWild Primary neural components; registration is an external input stage."""
import math
import torch
from torch import nn
from torch.nn import functional as F

class SpeakingFace(nn.Module):

    def __init__(self):
        super().__init__()
        self.audio = nn.Sequential(nn.LayerNorm(256), nn.Linear(256, 64), nn.GELU())
        self.lip = nn.Sequential(nn.LayerNorm(512), nn.Linear(512, 64), nn.GELU())
        self.global_lip = nn.Sequential(nn.LayerNorm(768), nn.Linear(768, 64), nn.GELU())
        self.join = nn.Sequential(nn.Linear(326, 96), nn.GELU())
        self.time = nn.ModuleList([nn.Conv1d(96, 96, 3, padding=d, dilation=d) for d in [1, 2, 4]])
        self.norm = nn.ModuleList([nn.GroupNorm(8, 96) for _ in range(3)])
        self.out = nn.Linear(96, 1)

    def forward(self, b):
        a = self.audio(b['audio'].float())
        l = self.lip(b['lip'].float())
        g = self.global_lip(b['tcn'].float())[:, None].expand(-1, 16, -1)
        x = self.join(torch.cat([a, l, a * l, (a - l).abs(), g, b['count'].float(), b['motion'].float()[..., None], b['mask'].float()[..., None]], -1)).transpose(1, 2)
        for (conv, norm) in zip(self.time, self.norm):
            x = x + F.gelu(norm(conv(x)))
        return self.out(x.transpose(1, 2)).squeeze(-1)

class MMRelation(nn.Module):

    def __init__(self):
        super().__init__()
        self.ap = nn.Linear(256, 128)
        self.audio = nn.Sequential(nn.Linear(257, 128), nn.GELU(), nn.Linear(128, 1))
        self.audio_condition = nn.Linear(2, 128, bias=False)
        self.face = nn.Linear(512, 128)
        self.lip = nn.Sequential(nn.LayerNorm(768), nn.Linear(768, 128))
        self.visual = nn.Sequential(nn.Linear(776, 256), nn.GELU(), nn.Linear(256, 128), nn.GELU(), nn.Linear(128, 1))
        self.face_scale = nn.Parameter(torch.tensor(0.0))
        nn.init.zeros_(self.visual[-1].weight)
        nn.init.zeros_(self.visual[-1].bias)

    def encode(self, b):
        return (F.normalize(self.ap(F.normalize(b['audio'].float(), dim=-1)), dim=-1), F.normalize(self.face(b['face'].float()), dim=-1), F.normalize(self.lip(b['tcn'].float()), dim=-1))

    def pairs(self, b, i, j, drop=None):
        (aa, ff, ll) = self.encode(b)
        a = F.normalize(b['audio'].float(), dim=-1)
        f = F.normalize(b['face'].float(), dim=-1)
        q = b['quality'].float()
        valid = b['valid'].bool()
        if drop is not None:
            valid = valid & ~drop
        ac = (a[i] * a[j]).sum(-1)
        fc = (f[i] * f[j]).sum(-1)
        lc = (ll[i] * ll[j]).sum(-1)
        ok = valid[i] & valid[j]
        ap = torch.cat([(aa[i] - aa[j]).abs(), aa[i] * aa[j]], -1)
        fp = torch.cat([(ff[i] - ff[j]).abs(), ff[i] * ff[j]], -1)
        lp = torch.cat([(ll[i] - ll[j]).abs(), ll[i] * ll[j]], -1)
        u = self.audio[-1](F.gelu(self.audio[0](torch.cat([ap, ac[:, None]], -1)) + self.audio_condition(torch.stack([torch.minimum(q[i, 0], q[j, 0]), torch.maximum(q[i, 0], q[j, 0])], -1)))).squeeze(-1)
        x = torch.cat([ap, fp * ok[:, None], lp * ok[:, None], ac[:, None], (fc * ok)[:, None], (lc * ok)[:, None], ok.float()[:, None], torch.minimum(q[i, 1:], q[j, 1:]), torch.maximum(q[i, 1:], q[j, 1:])], -1)
        assert x.shape[1] == 776
        av = u + (F.softplus(self.face_scale) * (fc - 0.3) + self.visual(x).squeeze(-1)) * ok
        return (av, u)

class ActivityPrimary(nn.Module):

    def __init__(self):
        super().__init__()
        self.audio = nn.Sequential(nn.Linear(260, 128), nn.GELU())
        self.identity = nn.Linear(256, 128)
        self.visual = nn.Sequential(nn.Linear(9, 64), nn.GELU(), nn.Linear(64, 64))
        self.gate = nn.Linear(9, 64)
        self.join = nn.Sequential(nn.Linear(576, 128), nn.GELU())
        self.time = nn.ModuleList([nn.Conv1d(128, 128, 3, padding=d, dilation=d) for d in [1, 2, 4]])
        self.norm = nn.ModuleList([nn.GroupNorm(8, 128) for _ in range(3)])
        self.output = nn.Linear(128, 1)
        self.bank_query = nn.Linear(256, 128, bias=False)
        self.bank_key = nn.Linear(256, 128, bias=False)
        self.bank_delta = nn.Linear(256, 128, bias=False)
        self.match = nn.Linear(6, 128)
        self.competition = nn.MultiheadAttention(128, 4, batch_first=True, dropout=0.0)
        nn.init.zeros_(self.bank_delta.weight)
        nn.init.zeros_(self.match.weight)
        nn.init.zeros_(self.match.bias)
        nn.init.zeros_(self.competition.out_proj.weight)
        nn.init.zeros_(self.competition.out_proj.bias)

    def forward(self, b):
        h = F.layer_norm(b['h_temporal'].float(), (256,))
        (B, T, _) = h.shape
        proto = F.normalize(b['prototype_vectors'].float(), dim=-1)
        K = proto.shape[1]
        refs = F.normalize(b['anchor_vectors'].float(), dim=-1)
        weight = b['anchor_weight'].float()
        zp = F.normalize(b['query_primary'].float(), dim=-1)
        zs = F.normalize(b['query_secondary'].float(), dim=-1)
        sim_p = torch.einsum('bd,bksd->bks', zp, refs)
        sim_s = torch.einsum('bd,bksd->bks', zs, refs)
        logit = torch.einsum('bth,bksh->bkts', self.bank_query(h), self.bank_key(refs)) / math.sqrt(128)
        logit = logit + 4 * sim_s[:, :, None] + weight.clamp_min(1e-12).log()[:, :, None]
        att = logit.softmax(-1)
        reg = torch.einsum('bkts,bksd->bktd', att, refs)
        identity = self.identity(proto)[:, :, None] + self.bank_delta(reg - proto[:, :, None])
        audio = self.audio(torch.cat([h, b['count_probs'].float()], -1))
        a = audio[:, None].expand(-1, K, -1, -1)
        v = b['visual_primary'].float()
        visual = self.visual(v) * self.gate(v).sigmoid() * v[..., 6:7].clamp(0, 1)
        valid = weight > 0
        den = weight.sum(-1).clamp_min(1e-12)
        stats = torch.stack([sim_p.masked_fill(~valid, -1).max(-1).values, sim_s.masked_fill(~valid, -1).max(-1).values, (sim_p * weight).sum(-1) / den, (sim_s * weight).sum(-1) / den, valid.float().sum(-1).log1p() / math.log(17), b['binding_confidence'].float()], -1)
        x = self.join(torch.cat([a, identity, a * identity, (a - identity).abs(), visual], -1)) + self.match(stats)[:, :, None]
        x = x.reshape(B * K, T, 128).transpose(1, 2)
        for (conv, norm) in zip(self.time, self.norm):
            x = x + F.gelu(norm(conv(x)))
        x = x.transpose(1, 2).reshape(B, K, T, 128)
        query = x.permute(0, 2, 1, 3).reshape(B * T, K, 128)
        mask = ~b['candidate_mask'][:, None].expand(-1, T, -1).reshape(B * T, K)
        y = self.competition(query, query, query, key_padding_mask=mask, need_weights=False)[0]
        x = x + y.reshape(B, T, K, 128).permute(0, 2, 1, 3)
        return self.output(x).squeeze(-1).masked_fill(~b['candidate_mask'][:, :, None], -10000.0)
