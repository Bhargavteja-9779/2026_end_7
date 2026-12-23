"""Every number quoted in the manuscript is computed here from the machine-generated result files (no hand-typed results).
Usage: from scripts.manuscript_numbers import load; N = load('results/full')."""
import json, os
import numpy as np, pandas as pd

DIRN = {"A>B": "PTB-XL → Chapman/Ningbo", "B>A": "Chapman/Ningbo → PTB-XL", "A>A": "PTB-XL → PTB-XL", "B>B": "Chapman/Ningbo → Chapman/Ningbo"}

class Numbers:
    def __init__(self, res):
        self.res = res
        R = pd.read_csv(os.path.join(res, "raw_results.csv")); R["tag"] = R["tag"].fillna("")
        self.R = R; self.S = R[R.strategy != "DIAG"]; self.D = R[R.strategy == "DIAG"]
        self.stats = json.load(open(os.path.join(res, "statistics.json")))
        self.metrics = json.load(open(os.path.join(res, "metrics.json")))
        self.leak = json.load(open(os.path.join(res, "leakage_audit.json")))
        self.near = json.load(open(os.path.join(res, "near_duplicate_audit.json")))
        self.swap = pd.read_csv(os.path.join(res, "fold_swap.csv"))
        self.sens_t = pd.read_csv(os.path.join(res, "sensitivity_targets.csv"))
        self.rob = pd.read_csv(os.path.join(res, "robustness.csv")); self.rob["tag"] = self.rob["tag"].fillna("")
        self.sw = pd.read_csv(os.path.join(res, "prevalence_sweep.csv")); self.sw["tag"] = self.sw["tag"].fillna("")
        self.sub = pd.read_csv(os.path.join(res, "subgroups_raw.csv")) if os.path.exists(os.path.join(res, "subgroups_raw.csv")) else None

    # ---- generic accessors -------------------------------------------------------
    def s(self, d, strat, col, model="resnet1d", tag=""):
        g = self.S[(self.S.direction == d) & (self.S.model == model) & (self.S.tag == tag) & (self.S.strategy == strat)][col].dropna()
        return float(g.mean()), float(g.std(ddof=1)) if len(g) > 1 else 0.0, int(len(g))
    def dg(self, d, col, model="resnet1d", tag=""):
        g = self.D[(self.D.direction == d) & (self.D.model == model) & (self.D.tag == tag)][col].dropna()
        return float(g.mean()), float(g.std(ddof=1)) if len(g) > 1 else 0.0, int(len(g))
    def pct(self, d, strat, col, **k): m, sd, n = self.s(d, strat, col, **k); return f"{100*m:.1f}"
    def pctsd(self, d, strat, col, **k): m, sd, n = self.s(d, strat, col, **k); return f"{100*m:.1f} ± {100*sd:.1f}"
    def dpct(self, d, col, **k): m, sd, n = self.dg(d, col, **k); return f"{100*m:.1f}"
    def dnum(self, d, col, nd=3, **k): m, sd, n = self.dg(d, col, **k); return f"{m:.{nd}f}"
    def dnumsd(self, d, col, nd=3, **k): m, sd, n = self.dg(d, col, **k); return f"{m:.{nd}f} ± {sd:.{nd}f}"
    # bootstrap CIs
    def t0ci(self, d, key):
        v = self.stats["t0_ci"][d][key]; sc = 1.0 if key == "auroc" else 100.0
        return f"{sc*v['mean']:.1f}", f"{sc*v['ci95'][0]:.1f}", f"{sc*v['ci95'][1]:.1f}"
    def contrast(self, d, comp, metric="abs_sens_gap"):
        v = self.stats["tests"][d][comp][metric]; return 100 * v["mean_delta"], 100 * v["ci95"][0], 100 * v["ci95"][1], v["p"]
    def holm(self, d, comp):
        for r in self.stats["holm_family"]:
            if r["direction"] == d and r["comparison"] == comp: return r["p_holm"]
    def kgap(self, d, k): return 100 * self.metrics["k_star"][d]["gap_by_k"][str(k)]

def load(res="results/full"): return Numbers(res)

def fp(p):
    return "<0.001" if p < 0.001 else f"{p:.3f}"
