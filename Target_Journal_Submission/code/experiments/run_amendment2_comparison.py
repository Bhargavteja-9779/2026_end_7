"""Transparency analysis for Amendment 2: B->A strategies with the ORIGINAL adaptation pool (PTB-XL folds 1-8, preliminary logits) versus the AMENDED pool (fold 9)."""
import glob, os, sys, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.evaluation.strategies import run_seed
mode = sys.argv[1] if len(sys.argv) > 1 else "full"; out = os.path.join("results", mode); rows = []
for pool, pat in (("original: folds 1-8", "prelim_adapt_folds1to8/B2A_resnet1d_s*.npz"), ("amended: fold 9", "logits/B2A_resnet1d_s*.npz")):
    for p in sorted(glob.glob(os.path.join(out, pat))):
        if os.path.basename(p).split("_")[1] != "resnet1d": continue
        r = pd.DataFrame(run_seed(p, 0.95)); r["pool"] = pool; rows.append(r)
R = pd.concat(rows); R = R[R.strategy != "DIAG"]; R = R[R.strategy.isin(["T0_source_threshold", "T1_adabn", "T2_frm_em", "T2_frm_hdy", "T3_adabn_frm_em", "T5_oracle_labels", "T4_k100", "T4_k250", "T4_k1000"])]
t = R.groupby(["pool", "strategy"]).agg(sens=("sens", "mean"), gap=("abs_sens_gap", "mean"), gap_sd=("abs_sens_gap", "std")).round(4).reset_index()
t.to_csv(os.path.join(out, "tables", "table_amendment2_comparison.csv"), index=False); print(t.to_string())
