"""Third-site (Georgia) generalisation check, no retraining (protocol Amendment 3). Usage: python experiments/run_third_site.py --mode full"""
import glob, json, os, sys, tempfile
import numpy as np, pandas as pd, torch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data.datasets import duplicate_mask
from src.preprocessing.signal import zscore_records
from src.models.nets import build
from src.training.train import predict, adabn, get_device
from src.evaluation.strategies import run_seed
from src.statistics.bootstrap import compare, t0_ci_and_ppv_error

MODEL = os.environ.get("THIRD_MODEL", "resnet1d"); SEEDS = (11, 22, 33, 44, 55) if MODEL == "resnet1d" else (11, 22, 33); SUF = "" if MODEL == "resnet1d" else "_" + MODEL
mode = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "full"; out = os.path.join("results", mode); os.makedirs(os.path.join(out, "third_site"), exist_ok=True)
G = np.load("data/cache/georgia_100hz.npz", allow_pickle=True); X = np.asarray(G["X"], np.float32); y = G["y"].astype(int)
keep = ~duplicate_mask(G["X"]); n_dup = int((~keep).sum()); idx_all = np.where(keep)[0]
rng = np.random.RandomState(20260102); perm = rng.permutation(len(idx_all)); half = len(idx_all) // 2          # seed fixed in protocol Amendment 3
ad_idx, te_idx = np.sort(idx_all[perm[:half]]), np.sort(idx_all[perm[half:]])
Xa, Xt = zscore_records(X[ad_idx]), zscore_records(X[te_idx]); ya, yt = y[ad_idx], y[te_idx]; dev = get_device(); tmp = tempfile.mkdtemp(); paths = {"A>G": [], "B>G": []}
for dname, pref in (("A>G", "A2B"), ("B>G", "B2A")):
    for seed in SEEDS:
        src = dict(np.load(os.path.join(out, "logits", f"{pref}_{MODEL}_s{seed}.npz"), allow_pickle=True)); meta = json.loads(str(src["meta"]))
        model = build(MODEL); model.load_state_dict(torch.load(os.path.join(out, "checkpoints", f"{pref}_{MODEL}_s{seed}.pt"))); model.to(dev)
        m2 = adabn(model, Xa, dev)
        d = dict(val_y=src["val_y"], val_z=src["val_z"], test_y=yt, test_z=predict(model, Xt, dev), test_idx=te_idx, adapt_y=ya, adapt_z=predict(model, Xa, dev), adapt_idx=ad_idx,
                 test_z_abn=predict(m2, Xt, dev), adapt_z_abn=predict(m2, Xa, dev))
        meta["direction"] = dname; d["meta"] = json.dumps(meta); p = os.path.join(tmp, f"{dname.replace('>', '2')}_{MODEL}_s{seed}.npz"); np.savez(p, **d); paths[dname].append(p)
        print(dname, seed, "ok", flush=True)
rows = []
for dn in paths:
    for p in paths[dn]: rows += run_seed(p, 0.95)
R = pd.DataFrame(rows); R.to_csv(os.path.join(out, "third_site", f"raw_results_georgia{SUF}.csv"), index=False)
groups = np.arange(len(G["y"]))
comps = [("T2_frm_em", "T0_source_threshold"), ("T2_frm_hdy", "T0_source_threshold"), ("T1_adabn", "T0_source_threshold"), ("T3_adabn_frm_em", "T0_source_threshold"), ("T5_oracle_labels", "T0_source_threshold")]
stats = {"n_records": int(len(y)), "n_duplicates_removed": n_dup, "n_adapt": int(len(ya)), "n_test": int(len(yt)), "prev_adapt": float(ya.mean()), "prev_test": float(yt.mean()),
         "n_pos_test": int(yt.sum()), "n_af": int(G["y_af"].sum()), "n_flutter": int(G["y_fl"].sum()), "tests": {}, "t0_ci": {}}
for dn in paths:
    stats["tests"][dn] = compare(paths[dn], groups, comps, 0.95, B=2000); stats["t0_ci"][dn] = t0_ci_and_ppv_error(paths[dn], groups, 0.95, B=2000)
import shutil; os.makedirs(os.path.join(out, "third_site", "logits" + SUF), exist_ok=True)
for dn in paths:
    for q in paths[dn]: shutil.copy(q, os.path.join(out, "third_site", "logits" + SUF))
# Holm adjustment over the 10 Georgia contrasts (exploratory family) and joint bootstrap including source-threshold selection
from src.statistics.bootstrap import holm
from src.data.datasets import site_splits
from src.evaluation.metrics import threshold_for_sens
from src.evaluation.strategies import load_logits
keys = [(dn, c) for dn in stats["tests"] for c in stats["tests"][dn]]; adj = holm([stats["tests"][dn][c]["abs_sens_gap"]["p"] for dn, c in keys])
for (dn, c), pa in zip(keys, adj): stats["tests"][dn][c]["abs_sens_gap"]["holm_p"] = float(pa)
spA, _ = site_splits("data/cache", "A"); spB, _ = site_splits("data/cache", "B"); stats["joint_bootstrap"] = {}
for dn, vg in (("A>G", spA["groups"][spA["val"]]), ("B>G", np.arange(len(spB["val"])))):
    rng = np.random.RandomState(11); ds = [load_logits(q) for q in paths[dn]]; ut, it = np.unique(groups[te_idx], return_inverse=True); uv, iv = np.unique(vg, return_inverse=True); out_s = []
    for _ in range(1000):
        cv = rng.randint(0, len(uv), len(uv)); idxv = np.concatenate([np.where(iv == c)[0] for c in cv]) if len(uv) < 3000 else rng.randint(0, len(iv), len(iv))
        wt = np.bincount(rng.randint(0, len(ut), len(ut)), minlength=len(ut))[it].astype(np.float32); se = []
        for d_ in ds:
            tv = threshold_for_sens(d_["val_y"][idxv], d_["val_z"][idxv], 0.95); fl = d_["test_z"] >= tv; yy = d_["test_y"]; se.append((wt * (fl & (yy == 1))).sum() / (wt * (yy == 1)).sum())
        out_s.append(np.mean(se))
    stats["joint_bootstrap"][dn] = dict(sens_ci95=[float(np.percentile(out_s, 2.5)), float(np.percentile(out_s, 97.5))], sens_sd=float(np.std(out_s)))
json.dump(stats, open(os.path.join(out, "third_site", f"statistics_georgia{SUF}.json"), "w"), indent=1)
S = R[R.strategy != "DIAG"]; D = R[R.strategy == "DIAG"]
print(D.groupby("direction")[["target_auroc", "target_auprc", "sens_source_val", "fpr_source_val", "sens_target_at_tau_s", "fpr_target_at_tau_s", "ppv_observed", "ppv_labelshift_true_prev"]].mean().round(3).T)
print(S.groupby(["direction", "strategy"])[["sens", "spec", "abs_sens_gap", "flag_rate"]].mean().round(3).to_string())
print(json.dumps(stats["t0_ci"], indent=0)[:900])
