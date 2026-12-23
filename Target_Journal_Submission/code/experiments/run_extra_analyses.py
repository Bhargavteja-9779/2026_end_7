"""Secondary analyses computed from stored logits: sensitivity at fixed specificity (diagnostic), sensitivity targets 0.90/0.98, B->A fold swap,
Amendment-2 comparison (only if the preliminary logits exist). Usage: python experiments/run_extra_analyses.py --mode full"""
import glob, os, subprocess, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.evaluation.strategies import load_logits
mode = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "quick"; out = os.path.join("results", mode); os.makedirs(os.path.join(out, "tables"), exist_ok=True)
rows = []
for dr in ("A2B", "B2A"):
    for m in ("resnet1d", "hrv_hgb", "tinycnn", "inception"):
        for p in sorted(glob.glob(os.path.join(out, "logits", f"{dr}_{m}_s*.npz"))):
            d = load_logits(p); y = d["test_y"]; z = d["test_z"]
            for sp in (0.95, 0.99): rows.append(dict(dr=dr, model=m, spec=sp, sens=float((z[y == 1] > np.quantile(z[y == 0], sp)).mean())))
if rows:
    t = pd.DataFrame(rows).groupby(["dr", "model", "spec"]).sens.agg(["mean", "std", "count"]).round(3).reset_index(); t.to_csv(os.path.join(out, "tables", "table_sens_at_fixed_spec.csv"), index=False)
py = sys.executable
for cmd in (f"{py} experiments/run_sensitivity_targets.py --mode {mode}", f"{py} experiments/run_fold_swap.py {mode}"):
    subprocess.run(cmd, shell=True, check=True)
if os.path.isdir(os.path.join(out, "prelim_adapt_folds1to8")): subprocess.run(f"{py} experiments/run_amendment2_comparison.py {mode}", shell=True, check=True)
