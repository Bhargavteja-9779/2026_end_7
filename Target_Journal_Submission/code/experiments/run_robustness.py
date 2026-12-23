"""Perturbation robustness on saved main-model checkpoints (seeds_secondary), both cross-site directions."""
import argparse, os, sys, yaml
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import pandas as pd, torch
from src.data.datasets import Bundle
from src.evaluation.robustness import robustness_table

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", default="quick"); a = ap.parse_args()
    cfg = yaml.safe_load(open("config/default.yaml")); m = cfg["modes"][a.mode]; out = os.path.join(cfg["paths"]["results"], a.mode)
    torch.set_num_threads(int(os.environ.get("NTHREADS", 4)))
    b = Bundle(cfg["paths"]["cache"], label="afafl"); b = b.subsample(m["subset"]) if m["subset"] else b
    rows = []
    for d in ("A>B", "B>A"):
        for s in m["seeds_secondary"]:
            rows += robustness_table(b, d, s, "resnet1d", out, cfg["sensitivity_target"]); print("robustness", d, s, flush=True)
    pd.DataFrame(rows).to_csv(os.path.join(out, "robustness.csv"), index=False)
