"""Classification and bootstrap functions adapted from the saved analyses."""
import numpy as np
from verify import holm

K = 4
def macro_f1(y, p):
    cm = np.bincount(y * K + p, minlength=K * K).reshape(K, K)
    tp = np.diag(cm); den = cm.sum(0) + cm.sum(1)
    present = cm.sum(1) > 0
    return float(np.mean(np.where(den > 0, 2 * tp / np.maximum(den, 1), 0)[present]))
def accuracy(y, p): return float((y == p).mean())
def bootstrap_distinct_items(Pa, ya, Pb, yb, B=10000, seed=42):
    rng = np.random.default_rng(seed); S = Pa.shape[0]
    ra, rb = (Pa == ya).astype(float), (Pb == yb).astype(float)
    obs = ra.mean() - rb.mean(); diffs = np.empty(B)
    for b in range(B):
        ss = rng.integers(0, S, S)
        ia, ib = rng.integers(0, ra.shape[1], ra.shape[1]), rng.integers(0, rb.shape[1], rb.shape[1])
        diffs[b] = ra[ss][:, ia].mean() - rb[ss][:, ib].mean()
    return obs, diffs
def bootstrap_paired(P1, P2, y, metric, B=10000, seed=42):
    rng = np.random.default_rng(seed); S, n = P1.shape
    obs = np.mean([metric(y, P1[s]) - metric(y, P2[s]) for s in range(S)])
    diffs = np.empty(B)
    for b in range(B):
        ss = rng.integers(0, S, S); ii = rng.integers(0, n, n)
        diffs[b] = np.mean([metric(y[ii], P1[s, ii]) - metric(y[ii], P2[s, ii]) for s in ss])
    return obs, diffs
def p_add1(d): return float(min(1.0, 2 * min((d <= 0).sum() + 1, (d >= 0).sum() + 1) / (len(d) + 1)))
def prf(y, p, w=None):
    m = np.bincount(4*y+p, weights=w, minlength=16).reshape(4,4); P_ = np.diag(m) / np.maximum(m.sum(0), 1e-12); R_ = np.diag(m) / np.maximum(m.sum(1), 1e-12)
    return P_, R_, np.where(P_ + R_ > 0, 2 * P_ * R_ / np.maximum(P_ + R_, 1e-12), 0)


def pooled(probabilities, balanced=False):
    """For MA, DZ, TN in order, use one [seeds, items, 4] array per corpus."""
    if len(probabilities) != 3:
        raise ValueError('Expected MYC Latin, NArabizi and TUNIZI')
    seeds = len(probabilities[0])
    for p in probabilities:
        if (p.ndim != 3 or p.shape[0] != seeds or not seeds or p.shape[2] != 4
                or not p.shape[1] or not np.isfinite(p).all() or np.min(p)<0
                or not np.allclose(p.sum(2), 1, atol=.002)):
            raise ValueError("Invalid probability array")
    gold = np.concatenate([np.full(p.shape[1],i) for i,p in enumerate(probabilities)])
    w = None
    if balanced:
        w = np.concatenate([np.full(p.shape[1],1/p.shape[1]) for p in probabilities])
    vals = np.array([prf(gold,p.argmax(1),w) for p in np.concatenate(probabilities,axis=1)])
    return dict(precision=vals[:,0,:3], recall=vals[:,1,:3], f1=vals[:,2,:3],
                macro_recall=vals[:,1,:3].mean(axis=1), macro_f1=vals[:,2,:3].mean(axis=1))


def summarize_family(distributions):
    """Percentile intervals and capped two-sided add-one p-values, including ties."""
    ds = [np.asarray(x) for x in distributions]
    if any(d.ndim != 1 or not len(d) or not np.isfinite(d).all() for d in ds):
        raise ValueError('Expected vectors of finite differences')
    ps = [p_add1(d) for d in ds]
    return [(np.percentile(d, [2.5,97.5]), p, adj) for d,p,adj in zip(ds,ps,holm(ps))]
