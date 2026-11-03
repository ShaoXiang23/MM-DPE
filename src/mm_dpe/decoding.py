"""Original capacity-three physical-view pooling and unit-DER Bayes decoder.

Inference definitions only: no target construction, losses, or optimizers.
"""
import numpy as np
import torch

def require(ok, message):
    if not ok:
        raise ValueError(message)

def geometry(d, duration):
    (n, k, t) = d['draft'].shape
    require(t == 16 and duration > 0, 'Unexpected crop geometry')
    starts = np.asarray(d['arrays']['starts'], np.int64)[:, None]
    aa = np.minimum(starts + np.arange(t)[None] * 1920, duration)
    bb = np.minimum(aa + 1920, np.minimum(starts + 30720, duration))
    own = d['prediction']['owned_intervals'].numpy()
    owned = own[..., 1] > own[..., 0]
    aa = np.where(owned, own[..., 0], aa)
    bb = np.where(owned, own[..., 1], bb)
    valid = bb > aa
    extra = ~owned & valid
    editable = d['editable'].clone() | torch.from_numpy(extra)[:, None, :]
    editable &= torch.from_numpy(valid)[:, None, :]
    require(not ((editable ^ d['editable']) & torch.from_numpy(owned)[:, None, :]).any(), 'Original owner eligibility changed')
    return dict(left=aa, right=bb, owned=owned, valid=valid, extra=extra, editable=editable, duration=int(duration))

def interval_coverage(left, right, duration, enabled=None):
    if enabled is None:
        enabled = right > left
    (aa, bb) = (left[enabled], right[enabled])
    edges = np.unique(np.r_[0, duration, aa, bb])
    (ia, ib) = (np.searchsorted(edges, aa), np.searchsorted(edges, bb))
    change = np.zeros(len(edges), np.int64)
    np.add.at(change, ia, 1)
    np.add.at(change, ib, -1)
    count = np.cumsum(change)[:-1]
    return (edges, count)

def posterior_moments(margin, valid, count, draft, editable):
    """Exact constrained existing capacity3 posterior, avoiding2**K states.

    Returns per-identity inclusion and count probabilities. Immutable active
    identities are conditioned exactly; no large-logit approximation is needed.
    """
    m = margin.double()
    (valid, draft, editable) = (valid.bool(), draft.bool(), editable.bool())
    forced = valid & ~editable & draft
    optional = valid & editable
    fixed_n = forced.sum(-1)
    require(bool((fixed_n <= 3).all()), 'Immutable draft exceeds capacity3')
    (b, k) = m.shape
    initial = m.new_full((b, 4), -torch.inf)
    initial[:, 0] = 0
    prefix = [initial]
    for i in range(k):
        old = prefix[-1]
        inc = torch.nn.functional.pad(old[:, :-1] + m[:, i, None], (1, 0), value=-torch.inf)
        prefix.append(torch.where(optional[:, i, None], torch.logaddexp(old, inc), old))
    suffix = [None] * (k + 1)
    suffix[k] = initial
    for i in range(k - 1, -1, -1):
        old = suffix[i + 1]
        inc = torch.nn.functional.pad(old[:, :-1] + m[:, i, None], (1, 0), value=-torch.inf)
        suffix[i] = torch.where(optional[:, i, None], torch.logaddexp(old, inc), old)
    size = torch.arange(4, device=m.device)[None].expand(b, -1)
    total_size = size + fixed_n[:, None]
    prior = count.double().gather(1, total_size.clamp_max(3))
    prior = prior.masked_fill((total_size > 3) | (size > optional.sum(-1)[:, None]), -torch.inf)
    z_by_size = prefix[-1] + prior
    logz = z_by_size.logsumexp(-1)
    require(bool(torch.isfinite(logz).all()), 'No feasible view posterior')
    psize = torch.zeros_like(prior)
    psize.scatter_add_(1, total_size.clamp_max(3), (z_by_size - logz[:, None]).exp())
    identity = forced.double()
    for i in range(k):
        others = []
        for n in range(3):
            others.append(torch.stack([prefix[i][:, j] + suffix[i + 1][:, n - j] for j in range(n + 1)], -1).logsumexp(-1))
        others = torch.stack(others, -1)
        log_in = (others + m[:, i, None] + prior[:, 1:]).logsumexp(-1) - logz
        identity[:, i] += torch.where(optional[:, i], log_in.exp(), torch.zeros_like(log_in))
    require(bool(torch.isfinite(identity).all() and torch.isfinite(psize).all()), 'Nonfinite posterior moments')
    require(torch.allclose(identity.sum(-1), (psize * torch.arange(4, device=m.device)).sum(-1), atol=2e-10, rtol=2e-10), 'Count and identity moments disagree')
    return (identity, psize)

def minimum_risk(identity, count, force_on=None, force_off=None, preferred=None):
    """Exact Bayes action for unit DER: E[max(N,|A|)]-sum_i P(i in truth).

    For each feasible action size, choose the most probable optional identities.
    This is a decision calculation, not an independent-Bernoulli model.
    """
    (p, q) = (np.asarray(identity), np.asarray(count))
    (b, k) = p.shape
    on = np.zeros((b, k), bool) if force_on is None else np.asarray(force_on, bool)
    off = np.zeros((b, k), bool) if force_off is None else np.asarray(force_off, bool)
    require(not np.any(on & off), 'Inconsistent action constraints')
    fixed = on.sum(-1)
    require(np.all(fixed <= 3), 'No legal action at capacity3')
    order = np.argsort(-np.where(on | off, -np.inf, p), axis=-1, kind='stable')
    result = on.copy()
    chosen_risk = np.full(b, np.inf)
    for size in range(4):
        choose = size - fixed
        feasible = (choose >= 0) & (choose <= (~(on | off)).sum(-1))
        action = on.copy()
        for j in range(min(size, k)):
            eligible = feasible & (j < choose)
            action[np.flatnonzero(eligible), order[eligible, j]] = True
        risk = (q * np.maximum(np.arange(4)[None], size)).sum(-1) - (p * action).sum(-1)
        improve = feasible & (risk < chosen_risk - 1e-12)
        (result[improve], chosen_risk[improve]) = (action[improve], risk[improve])
    if preferred is not None:
        pref = np.asarray(preferred, bool)
        feasible = (pref | ~on).all(-1) & (~pref | ~off).all(-1) & (pref.sum(-1) <= 3)
        risk = (q * np.maximum(np.arange(4)[None], pref.sum(-1)[:, None])).sum(-1) - (p * pref).sum(-1)
        use = feasible & (risk <= chosen_risk + 1e-12)
        (result[use], chosen_risk[use]) = (pref[use], risk[use])
    return (result, chosen_risk)

def pool_views(geo, identity, count, d, *, only_owned=False):
    (n, k, t) = d['draft'].shape
    (left, right) = (geo['left'], geo['right'])
    enabled = geo['owned'] if only_owned else geo['valid']
    (aa, bb) = (left[enabled], right[enabled])
    (edges, coverage) = interval_coverage(left, right, geo['duration'], enabled)
    (ii, jj) = (np.searchsorted(edges, aa), np.searchsorted(edges, bb))
    ps = np.asarray(identity).reshape(n, t, k)[enabled]
    qs = np.asarray(count).reshape(n, t, 4)[enabled]
    ip = np.zeros((len(edges), k))
    cp = np.zeros((len(edges), 4))
    np.add.at(ip, ii, ps)
    np.add.at(ip, jj, -ps)
    np.add.at(cp, ii, qs)
    np.add.at(cp, jj, -qs)
    ip = np.cumsum(ip, 0)[:-1] / np.maximum(1, coverage[:, None])
    cp = np.cumsum(cp, 0)[:-1] / np.maximum(1, coverage[:, None])
    own = d['prediction']['owned_intervals'].numpy()
    mask = geo['owned']
    (oa, ob) = (own[..., 0][mask], own[..., 1][mask])
    order = np.argsort(oa)
    (oa, ob) = (oa[order], ob[order])
    mid = edges[:-1]
    index = np.searchsorted(oa, mid, side='right') - 1
    present = (index >= 0) & (mid < ob[index.clip(0)])
    dr = d['draft'].permute(0, 2, 1).numpy()[mask][order]
    ed = d['editable'].permute(0, 2, 1).numpy()[mask][order]
    on = np.zeros_like(ip, dtype=bool)
    off = np.zeros_like(on)
    on[present] = (dr & ~ed)[index[present]]
    off[present] = (~dr & ~ed)[index[present]]
    (pred, risk) = minimum_risk(ip, cp, on, off)
    return (edges, pred, dict(coverage=coverage, identity=ip, count=cp, risk=risk))
