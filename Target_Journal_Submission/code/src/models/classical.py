"""Classical (RR-irregularity features + logistic regression) and conventional-ML (same features + gradient boosting) baselines."""
import json, os, time, numpy as np
from concurrent.futures import ProcessPoolExecutor
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from src.preprocessing.signal import rr_features
from src.data.datasets import direction_parts

def _chunk(X): return rr_features(X)

def compute_features(Xraw, workers=4):
    chunks = np.array_split(np.arange(len(Xraw)), workers * 8)
    with ProcessPoolExecutor(workers) as ex:
        return np.concatenate(list(ex.map(_chunk, [Xraw[c] for c in chunks])))

def get_features(bundle, site, cache_dir):
    p = os.path.join(cache_dir, f"rrfeat_{site}.npy")
    if os.path.exists(p): return np.load(p)
    F = compute_features(bundle.Xraw(site)); np.save(p, F); return F

def make(name, seed):
    if name == "hrv_lr":
        return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000, random_state=seed))
    return HistGradientBoostingClassifier(max_iter=200, learning_rate=0.06, max_leaf_nodes=15, l2_regularization=1.0, random_state=seed)

def run_classical(bundle, direction, name, seed, out_dir, cache_dir):
    tag = ""; path = os.path.join(out_dir, "logits", f"{direction.replace('>', '2')}_{name}_s{seed}.npz")
    if os.path.exists(path): return path
    parts = direction_parts(bundle, direction); feats = {}
    def get(key):
        site, part = parts[key]; F = get_features(bundle, site, cache_dir); idx = bundle.split[site][part]
        return F[idx], bundle.y(site)[idx], idx
    Xtr, ytr, _ = get("train"); t0 = time.time(); mdl = make(name, seed).fit(Xtr, ytr); sec = time.time() - t0
    score = (lambda X: mdl.decision_function(X))
    Xv, yv, _ = get("val"); out = dict(val_y=yv, val_z=score(Xv))
    for key in ("test", "internal_test", "adapt"):
        if key in parts:
            X, y, idx = get(key); out[f"{key}_y"] = y; out[f"{key}_z"] = score(X); out[f"{key}_idx"] = idx
    t = time.time(); [score(Xv[:1]) for _ in range(50)]; lat = (time.time() - t) / 50 * 1000
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, **out, meta=json.dumps(dict(direction=direction, model=name, seed=seed, norm="n/a", tag=tag, params=0, macs=0,
                        latency_ms_cpu_b1=lat, train_sec=sec, hist=[], epochs=0, device="cpu")))
    return path
