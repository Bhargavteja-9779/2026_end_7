import numpy as np
from sklearn.metrics import roc_auc_score, average_precision_score

def sigmoid(z): return 1 / (1 + np.exp(-np.clip(z, -50, 50)))

def threshold_for_sens(y, s, target):
    """Threshold t such that sensitivity(s>=t) >= target with the highest t (lowest false-positive rate). Needs >=1 positive."""
    pos = np.sort(s[y == 1])
    k = int(np.floor((1 - target) * len(pos)))            # number of positives allowed below the threshold
    return pos[k]

def confusion(y, s, t):
    p = s >= t
    tp = int((p & (y == 1)).sum()); fp = int((p & (y == 0)).sum()); fn = int((~p & (y == 1)).sum()); tn = int((~p & (y == 0)).sum())
    return tp, fp, fn, tn

def op_metrics(y, s, t):
    tp, fp, fn, tn = confusion(y, s, t)
    sens = tp / max(tp + fn, 1); spec = tn / max(tn + fp, 1)
    ppv = tp / max(tp + fp, 1) if tp + fp else np.nan
    npv = tn / max(tn + fn, 1)
    return dict(sens=sens, spec=spec, ppv=ppv, npv=npv, flag_rate=(tp + fp) / len(y), tp=tp, fp=fp, fn=fn, tn=tn)

def ece(y, p, bins=10):
    edges = np.linspace(0, 1, bins + 1); e = 0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (p >= lo) & (p < hi) if hi < 1 else (p >= lo) & (p <= hi)
        if m.sum(): e += m.mean() * abs(y[m].mean() - p[m].mean())
    return e

def discrimination(y, s):
    return dict(auroc=roc_auc_score(y, s), auprc=average_precision_score(y, s))

def net_benefit(y, p, pt):
    """Decision-curve net benefit at threshold probability pt (Vickers & Elkin 2006)."""
    n = len(y); t = p >= pt
    tp = (t & (y == 1)).sum(); fp = (t & (y == 0)).sum()
    return tp / n - fp / n * pt / (1 - pt)
