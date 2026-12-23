"""Near-duplicate audit: cosine similarity of 12-lead z-scored signals decimated to 25 Hz (lead II + V1 + I, 3x250 dims), random-projected to 96 dims,
exact k-NN within each site; reports pairs with cosine >= threshold that fall in DIFFERENT partitions (train/val/adapt/test) of the primary split,
and (A vs B) cross-site pairs."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sklearn.neighbors import NearestNeighbors
from src.data.datasets import Bundle, load_site, duplicate_mask
from src.preprocessing.signal import zscore_records

def feats(X, rs):
    Z = zscore_records(X)[:, [0, 1, 6], ::4]; Z = Z.reshape(len(Z), -1); Z = Z - Z.mean(1, keepdims=True)
    R = rs.randn(Z.shape[1], 96).astype(np.float32) / np.sqrt(96); F = Z @ R
    return F / (np.linalg.norm(F, axis=1, keepdims=True) + 1e-9)

def run(cache, out, thr=0.995):
    rs = np.random.RandomState(0); b = Bundle(cache, label="afafl"); res = {"threshold_cosine": thr}
    for site in "AB":
        X = load_site(cache, site)["X"]; F = feats(X, rs); keep = np.zeros(len(X), bool)
        part = np.full(len(X), "", object)
        for k in ("train", "val", "test", "adapt"):
            if site == "A" and k == "adapt": continue
            part[b.split[site][k]] = k
        keep = part != ""; idx = np.where(keep)[0]
        nn = NearestNeighbors(n_neighbors=2, metric="cosine", algorithm="brute", n_jobs=1).fit(F[idx]); d, j = nn.kneighbors(F[idx])
        sim = 1 - d[:, 1]; nb = idx[j[:, 1]]; hit = sim >= thr
        cross = hit & (part[idx] != part[nb])
        res[site] = dict(n=int(len(idx)), n_with_near_duplicate=int(hit.sum()), n_across_partitions=int(cross.sum()),
                         label_agreement_among_across=float(np.mean(load_site(cache, site)["y"][idx][cross] == load_site(cache, site)["y"][nb[cross]])) if cross.any() else None,
                         test_records_with_near_duplicate_in_other_partition=int(((part[idx] == "test") & cross).sum()))
        print(site, res[site], flush=True)
    json.dump(res, open(out, "w"), indent=1)
if __name__ == "__main__": run(sys.argv[1], sys.argv[2])
