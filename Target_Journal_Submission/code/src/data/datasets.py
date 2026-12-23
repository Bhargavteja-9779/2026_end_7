"""Site loaders and the pre-specified splits (see experiments/protocol.md)."""
import hashlib, os
import numpy as np
from src.preprocessing.signal import zscore_records

B_SPLIT_SEED = 20260101
_SIGNAL_CACHE = {}      # process-wide: one normalisation variant held at a time (memory)

def load_site(cache_dir, site):
    f = {"A": "ptbxl_100hz.npz", "B": "chapman_100hz.npz"}[site]
    d = np.load(os.path.join(cache_dir, f), allow_pickle=True)
    return {k: d[k] for k in d.files}

def duplicate_mask(X):
    """True for the 2nd..nth occurrence of an exactly identical stored signal (md5 of the float16 100 Hz array). These are removed before splitting."""
    seen, dup = set(), np.zeros(len(X), bool)
    for i, x in enumerate(X):
        h = hashlib.md5(x.tobytes()).hexdigest()
        if h in seen: dup[i] = True
        seen.add(h)
    return dup

def label_arrays(d, label):
    """label='afafl' (primary): AF or flutter positive. label='af' (secondary): AF positive; records with flutter but no AF are removed."""
    if label in ("afafl", "afafl_noprec"):      # "_noprec": same labels; B records without valid precordial leads are removed in site_splits
        return d["y"], np.ones(len(d["y"]), bool)
    return d["y_af"], ~((d["y_fl"] == 1) & (d["y_af"] == 0))

def site_splits(cache_dir, site, cap_train=None, label="afafl"):
    """Return dict(name -> index array) for a site. Partition membership is decided on the full record list and only then filtered
    by the label variant, so the primary and secondary analyses share exactly the same partitions."""
    d = load_site(cache_dir, site)
    y, keep = label_arrays(d, label)
    if label.endswith("_noprec") and site == "B":                 # Amendment-1 sensitivity analysis: drop records with flat (absent) precordial leads
        keep = keep & ~(np.asarray(d["X"], np.float32).std(2)[:, 6:] < 1e-6).all(1)
    keep = keep & ~duplicate_mask(d["X"])        # exact-duplicate signals (87 pairs in B, none in A): keep first occurrence only
    f = lambda idx: np.sort(idx[keep[idx]])
    if site == "A":
        fold = d["fold"]
        return dict(train=f(np.where(fold <= 8)[0]), val=f(np.where(fold == 9)[0]), test=f(np.where(fold == 10)[0]),
                    adapt=f(np.where(fold == 9)[0]), groups=d["patient_id"]), y   # Amendment 2: folds 9/10 are 100 % human-validated (folds 1-8: ~67 %)
    rng = np.random.RandomState(B_SPLIT_SEED)
    n = len(y); perm = rng.permutation(n)
    n_tr, n_va, n_ad = int(.60 * n), int(.10 * n), int(.15 * n)
    s = dict(train=f(perm[:n_tr]), val=f(perm[n_tr:n_tr + n_va]),
             adapt=f(perm[n_tr + n_va:n_tr + n_va + n_ad]), test=f(perm[n_tr + n_va + n_ad:]))
    if cap_train is not None and len(s["train"]) > cap_train:   # stratified cap, fixed seed
        tr = s["train"]; pos = tr[y[tr] == 1]; neg = tr[y[tr] == 0]
        k_pos = int(round(cap_train * y[tr].mean()))
        r2 = np.random.RandomState(B_SPLIT_SEED + 1)
        s["train"] = np.sort(np.concatenate([r2.choice(pos, k_pos, replace=False), r2.choice(neg, cap_train - k_pos, replace=False)]))
    s["groups"] = np.arange(n)           # B has no patient id: each record is its own cluster (limitation)
    return s, y

class Bundle:
    """Holds z-scored float32 signals of both sites (loaded lazily) and index splits."""
    def __init__(self, cache_dir, label="afafl"):
        self.cache_dir = cache_dir; self._X = {}; self._y = {}; self.split = {}; self.label = label
        a_split, ya = site_splits(cache_dir, "A", label=label)
        self.split["A"] = a_split; self._y["A"] = ya
        self.n_train_A = len(a_split["train"])
        b_split, yb = site_splits(cache_dir, "B", cap_train=self.n_train_A, label=label)
        self.split["B"] = b_split; self._y["B"] = yb
    def subsample(self, n, seed=0):
        """Quick-mode only: shrink every partition to at most n records (random, fixed seed)."""
        rs = np.random.RandomState(seed)
        for site in self.split:
            for k, v in list(self.split[site].items()):
                if k != "groups" and len(v) > n: self.split[site][k] = np.sort(rs.choice(v, n, replace=False))
        return self
    def X(self, site, norm="zscore"):
        """norm='zscore': per-record/lead z-score (default). norm='none': raw millivolts / 0.5 mV (fixed physical constant, no dataset statistics)."""
        k = (self.cache_dir, site, norm)
        if k not in _SIGNAL_CACHE:
            for old in [o for o in _SIGNAL_CACHE if o[2] != norm]:
                del _SIGNAL_CACHE[old]
            raw = load_site(self.cache_dir, site)["X"]
            _SIGNAL_CACHE[k] = zscore_records(raw) if norm == "zscore" else (raw.astype(np.float32) / 0.5).clip(-20, 20)
        return _SIGNAL_CACHE[k]
    def Xraw(self, site):
        return load_site(self.cache_dir, site)["X"]
    def y(self, site):
        return self._y[site]
    def get(self, site, part, norm="zscore"):
        idx = self.split[site][part]
        return self.X(site, norm)[idx], self._y[site][idx], idx

def direction_parts(bundle, direction):
    """direction in {'A>B','B>A','A>A','B>B'} -> dict of (site, part) for train/val/adapt/test."""
    s, t = direction.split(">")
    d = dict(train=(s, "train"), val=(s, "val"), test=(t, "test"))
    if s != t:
        d["adapt"] = (t, "adapt"); d["internal_test"] = (s, "test")
    return d

def duplicate_audit(Xraw_by_site):
    """Exact-duplicate signal audit within and across sites (md5 of the stored float16 signal)."""
    hs = {s: [hashlib.md5(x.tobytes()).hexdigest() for x in X] for s, X in Xraw_by_site.items()}
    out = {f"within_{s}": len(h) - len(set(h)) for s, h in hs.items()}
    if len(hs) == 2:
        a, b = hs.values(); out["across_sites"] = len(set(a) & set(b))
    return out
