"""Pre-specified sensitivity analysis: repeat the strategy comparison for source-sensitivity targets 0.90 and 0.98 (main model, all seeds)."""
import argparse, glob, os, sys, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.evaluation.strategies import run_seed

ap = argparse.ArgumentParser(); ap.add_argument("--mode", default="full"); a = ap.parse_args()
out = os.path.join("results", a.mode); rows = []
for tgt in (0.90, 0.98):
    for p in sorted(glob.glob(os.path.join(out, "logits", "*_resnet1d_s*.npz"))):
        if os.path.basename(p).split("_")[1] != "resnet1d": continue
        df = pd.DataFrame(run_seed(p, tgt, with_budget=False)); df = df[df.strategy.str.match(r"T[0-3]|T5|DIAG")]; rows.append(df)
R = pd.concat(rows); R.to_csv(os.path.join(out, "sensitivity_targets.csv"), index=False)
S = R[R.strategy != "DIAG"]
t = S[S.direction.isin(["A>B", "B>A"])].groupby(["direction", "target_sens", "strategy"]).agg(sens=("sens", "mean"), sd=("sens", "std"), gap=("abs_sens_gap", "mean"), flag=("flag_rate", "mean"), ppv=("ppv", "mean")).reset_index().round(4)
t.to_csv(os.path.join(out, "tables", "table_sensitivity_targets.csv"), index=False)
from experiments.make_report import md; md(t, os.path.join(out, "tables", "table_sensitivity_targets.md"))
print(t[t.strategy.isin(["T0_source_threshold", "T2_frm_em", "T1_adabn", "T5_oracle_labels"])].to_string())
