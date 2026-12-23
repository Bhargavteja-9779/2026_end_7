"""Retrain one ResNet-1D per direction (seed 11) from scratch into a scratch directory and compare the new test logits with the released ones."""
import os, sys, json, tempfile, numpy as np, torch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data.datasets import Bundle
from src.training.run_direction import run_one
torch.set_num_threads(int(os.environ.get("NTHREADS", 4)))
out = tempfile.mkdtemp(); os.makedirs(os.path.join(out, "logits")); os.makedirs(os.path.join(out, "checkpoints")); b = Bundle("data/cache", label="afafl"); res = {}
for direction in ("A>B", "B>A"):
    p = run_one(b, direction, "resnet1d", 11, 12, out, log=lambda *a: None)
    new = np.load(p, allow_pickle=True); old = np.load(os.path.join("results", "full", "logits", f"{direction.replace('>', '2')}_resnet1d_s11.npz"), allow_pickle=True)
    dz = np.abs(new["test_z"] - old["test_z"]); from sklearn.metrics import roc_auc_score
    res[direction] = dict(max_abs_logit_diff=float(dz.max()), mean_abs_logit_diff=float(dz.mean()), identical_ranking_fraction_top5pct=float(np.mean(np.argsort(-new["test_z"])[:int(.05*len(dz))] == np.argsort(-old["test_z"])[:int(.05*len(dz))])),
                          auroc_new=float(roc_auc_score(new["test_y"], new["test_z"])), auroc_old=float(roc_auc_score(old["test_y"], old["test_z"])))
    print(direction, res[direction], flush=True)
json.dump(res, open("results/full/determinism_check.json", "w"), indent=1)
import pandas as pd
from src.evaluation.strategies import run_seed
rows = []
for direction in ("A>B", "B>A"):
    nm = f"{direction.replace('>', '2')}_resnet1d_s11.npz"
    for tag, f in (("retrained", os.path.join(out, "logits", nm)), ("released", os.path.join("results", "full", "logits", nm))):
        r = pd.DataFrame(run_seed(f, 0.95, with_budget=False)); t0 = r[r.strategy == "T0_source_threshold"].iloc[0]; t1 = r[r.strategy == "T1_adabn"].iloc[0]
        rows.append(dict(file=nm, run=tag, sens_T0=round(t0.sens, 4), spec_T0=round(t0.spec, 4), thr=round(t0.threshold, 3), sens_T1=round(t1.sens, 4), auroc=round(r[r.strategy == "DIAG"].iloc[0].target_auroc, 4)))
pd.DataFrame(rows).to_csv("results/full/tables/table_determinism.csv", index=False)
