"""Supplementary analysis (not pre-registered; added after observing that PTB-XL folds 9 and 10 differ by 6-7 pp in sensitivity at fixed thresholds):
swap the roles of PTB-XL folds 9 and 10 in the B->A direction (fold 10 = adaptation pool / fold 9 = test). Same trained models; only roles change."""
import glob, os, sys, numpy as np, pandas as pd, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.evaluation.strategies import run_seed
SW = [("adapt_y", "test_y"), ("adapt_z", "test_z"), ("adapt_idx", "test_idx"), ("adapt_z_abn", "test_z_abn")]
mode = sys.argv[1] if len(sys.argv) > 1 else "full"; out = os.path.join("results", mode); rows = []; tmp = tempfile.mkdtemp()
for p in sorted(glob.glob(os.path.join(out, "logits", "B2A_resnet1d_s*.npz"))):
    d = dict(np.load(p, allow_pickle=True))
    for a, b in SW: d[a], d[b] = d[b], d[a]
    q = os.path.join(tmp, os.path.basename(p)); np.savez(q, **d); r = pd.DataFrame(run_seed(q, 0.95, with_budget=False)); r["variant"] = "folds 9/10 swapped"; rows.append(r)
R = pd.concat(rows); R = R[R.strategy != "DIAG"]; R.to_csv(os.path.join(out, "fold_swap.csv"), index=False)
t = R.groupby("strategy").agg(sens=("sens", "mean"), sd=("sens", "std"), spec=("spec", "mean"), gap=("abs_sens_gap", "mean")).round(4); t.to_csv(os.path.join(out, "tables", "table_fold_swap.csv")); print(t)
