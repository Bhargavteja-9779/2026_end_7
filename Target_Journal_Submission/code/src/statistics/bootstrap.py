"""Paired cluster bootstrap for deployment-strategy comparisons, McNemar tests, Holm correction."""
import numpy as np
from scipy.stats import binomtest
from src.evaluation.strategies import load_logits, strategy_thresholds

def cluster_weights(groups, B, rng):
    """B x n integer weights: draw clusters (patients) with replacement; record weight = number of times its cluster was drawn."""
    u, inv = np.unique(groups, return_inverse=True); k = len(u)
    W = np.zeros((B, len(groups)), np.float32)
    for b in range(B):
        c = np.bincount(rng.randint(0, k, k), minlength=k)
        W[b] = c[inv]
    return W

def weighted_metrics(W, flag, y):
    tp = W @ (flag & (y == 1)).astype(np.float32); fp = W @ (flag & (y == 0)).astype(np.float32)
    P = W @ (y == 1).astype(np.float32); N = W @ (y == 0).astype(np.float32)
    sens = tp / np.maximum(P, 1); spec = 1 - fp / np.maximum(N, 1)
    ppv = np.where(tp + fp > 0, tp / np.maximum(tp + fp, 1), np.nan)
    return dict(sens=sens, spec=spec, ppv=ppv, flag_rate=(tp + fp) / (P + N))

def flags_for(path, target=0.95):
    d = load_logits(path); th, ref = strategy_thresholds(d, target)
    return {k: (d[zk] >= t) for k, (t, zk, _) in th.items()}, d["test_y"], d["test_idx"]

def holm(pvals):
    """Holm-Bonferroni step-down adjusted p-values."""
    p = np.asarray(pvals, float); o = np.argsort(p); m = len(p); adj = np.empty(m); run = 0
    for r, i in enumerate(o):
        run = max(run, (m - r) * p[i]); adj[i] = min(run, 1.0)
    return adj

def boot_p(delta):
    delta = delta[np.isfinite(delta)]
    return float(min(1.0, 2 * min((delta <= 0).mean(), (delta >= 0).mean()) + 1 / (len(delta) + 1)))

def compare(paths, groups_by_idx, comparisons, target=0.95, B=2000, seed=1234):
    """paths: logit files of the same direction/model (different seeds) -> dict[(a,b)] with mean delta over seeds, 95% percentile CI,
    two-sided bootstrap p, and per-seed deltas. delta = metric(a) - metric(b); for 'abs_sens_gap' metric = |sens - target|."""
    rng = np.random.RandomState(seed)
    F = [flags_for(p, target) for p in paths]
    y = F[0][1]; idx = F[0][2]; groups = groups_by_idx[idx]
    assert all((f[2] == idx).all() for f in F)
    W = cluster_weights(groups, B, rng)
    out = {}
    for (a, b) in comparisons:
        per_seed = {m: [] for m in ("abs_sens_gap", "sens", "spec", "ppv", "flag_rate")}
        for fl, _, _ in F:
            if a not in fl or b not in fl: continue
            ma = weighted_metrics(W, fl[a], y); mb = weighted_metrics(W, fl[b], y)
            per_seed["abs_sens_gap"].append(np.abs(ma["sens"] - target) - np.abs(mb["sens"] - target))
            for m in ("sens", "spec", "ppv", "flag_rate"): per_seed[m].append(ma[m] - mb[m])
        if not per_seed["sens"]: continue
        res = {}
        for m, arrs in per_seed.items():
            D = np.nanmean(np.stack(arrs), 0)                  # average over seeds within each bootstrap replicate
            pt = np.nanmean([np.nanmean(x) for x in arrs])    # (replicate means are centred on the point estimate)
            res[m] = dict(mean_delta=float(np.nanmean(D)), ci95=[float(np.nanpercentile(D, 2.5)), float(np.nanpercentile(D, 97.5))], p=boot_p(D),
                          per_seed_mean_delta=[float(np.nanmean(x)) for x in arrs])
        out[f"{a}__minus__{b}"] = res
    return out

def mcnemar_flags(fa, fb, y):
    """Exact McNemar on paired decisions, separately among positives (sensitivity) and negatives (specificity)."""
    out = {}
    for name, m in (("positives", y == 1), ("negatives", y == 0)):
        b01 = int((fa[m] & ~fb[m]).sum()); b10 = int((~fa[m] & fb[m]).sum()); n = b01 + b10
        out[name] = dict(a_only=b01, b_only=b10, p=float(binomtest(b01, n, 0.5).pvalue) if n else 1.0)
    return out

def t0_ci_and_ppv_error(paths, groups_by_idx, target=0.95, B=2000, seed=4321):
    """For one direction/model (seeds in `paths`): cluster-bootstrap 95 % CIs of sensitivity, specificity, PPV, flag rate at the source threshold (T0),
    and of the PPV prediction error of the pure label-shift model (predicted PPV from source-validation sensitivity/FPR and the *resampled true
    target prevalence*, minus observed PPV). Values are averaged over seeds inside each replicate."""
    from src.evaluation.adaptation import label_shift_ppv
    rng = np.random.RandomState(seed); F = []; refs = []
    for p in paths:
        d = load_logits(p); th, ref = strategy_thresholds(d, target); t, zk, _ = th["T0_source_threshold"]
        F.append(d[zk] >= t); refs.append(ref); y = d["test_y"]; idx = d["test_idx"]
    W = cluster_weights(groups_by_idx[idx], B, rng); pi_b = (W @ (y == 1).astype(np.float32)) / W.sum(1)
    acc = {m: [] for m in ("sens", "spec", "ppv", "flag_rate", "ppv_err")}
    for fl, ref in zip(F, refs):
        m = weighted_metrics(W, fl, y)
        for k in ("sens", "spec", "ppv", "flag_rate"): acc[k].append(m[k])
        pred = np.array([label_shift_ppv(pi, ref["sens_s"], ref["fpr_s"]) for pi in pi_b]); acc["ppv_err"].append(pred - m["ppv"])
    out = {}
    for k, v in acc.items():
        D = np.nanmean(np.stack(v), 0); out[k] = dict(mean=float(np.nanmean(D)), ci95=[float(np.nanpercentile(D, 2.5)), float(np.nanpercentile(D, 97.5))])
    return out
