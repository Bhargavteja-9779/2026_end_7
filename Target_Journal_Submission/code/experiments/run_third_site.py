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

mode = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "full"; out = os.path.join("results", mode); os.makedirs(os.path.join(out, "third_site"), exist_ok=True)
G = np.load("data/cache/georgia_100hz.npz", allow_pickle=True); X = np.asarray(G["X"], np.float32); y = G["y"].astype(int)
keep = ~duplicate_mask(G["X"]); n_dup = int((~keep).sum()); idx_all = np.where(keep)[0]
rng = np.random.RandomState(20260102); perm = rng.permutation(len(idx_all)); half = len(idx_all) // 2          # seed fixed in protocol Amendment 3
ad_idx, te_idx = np.sort(idx_all[perm[:half]]), np.sort(idx_all[perm[half:]])
Xa, Xt = zscore_records(X[ad_idx]), zscore_records(X[te_idx]); ya, yt = y[ad_idx], y[te_idx]; dev = get_device(); tmp = tempfile.mkdtemp(); paths = {"A>G": [], "B>G": []}
for dname, pref in (("A>G", "A2B"), ("B>G", "B2A")):
    for seed in (11, 22, 33, 44, 55):
        src = dict(np.load(os.path.join(out, "logits", f"{pref}_resnet1d_s{seed}.npz"), allow_pickle=True)); meta = json.loads(str(src["meta"]))
        model = build("resnet1d"); model.load_state_dict(torch.load(os.path.join(out, "checkpoints", f"{pref}_resnet1d_s{seed}.pt"))); model.to(dev)
        m2 = adabn(model, Xa, dev)
        d = dict(val_y=src["val_y"], val_z=src["val_z"], test_y=yt, test_z=predict(model, Xt, dev), test_idx=te_idx, adapt_y=ya, adapt_z=predict(model, Xa, dev), adapt_idx=ad_idx,
                 test_z_abn=predict(m2, Xt, dev), adapt_z_abn=predict(m2, Xa, dev))
        meta["direction"] = dname; d["meta"] = json.dumps(meta); p = os.path.join(tmp, f"{dname.replace('>', '2')}_resnet1d_s{seed}.npz"); np.savez(p, **d); paths[dname].append(p)
        print(dname, seed, "ok", flush=True)
rows = []
for dn in paths:
    for p in paths[dn]: rows += run_seed(p, 0.95)
R = pd.DataFrame(rows); R.to_csv(os.path.join(out, "third_site", "raw_results_georgia.csv"), index=False)
groups = np.arange(len(G["y"]))
comps = [("T2_frm_em", "T0_source_threshold"), ("T2_frm_hdy", "T0_source_threshold"), ("T1_adabn", "T0_source_threshold"), ("T3_adabn_frm_em", "T0_source_threshold"), ("T5_oracle_labels", "T0_source_threshold")]
stats = {"n_records": int(len(y)), "n_duplicates_removed": n_dup, "n_adapt": int(len(ya)), "n_test": int(len(yt)), "prev_adapt": float(ya.mean()), "prev_test": float(yt.mean()),
         "n_pos_test": int(yt.sum()), "n_af": int(G["y_af"].sum()), "n_flutter": int(G["y_fl"].sum()), "tests": {}, "t0_ci": {}}
for dn in paths:
    stats["tests"][dn] = compare(paths[dn], groups, comps, 0.95, B=2000); stats["t0_ci"][dn] = t0_ci_and_ppv_error(paths[dn], groups, 0.95, B=2000)
json.dump(stats, open(os.path.join(out, "third_site", "statistics_georgia.json"), "w"), indent=1)
S = R[R.strategy != "DIAG"]; D = R[R.strategy == "DIAG"]
print(D.groupby("direction")[["target_auroc", "target_auprc", "sens_source_val", "fpr_source_val", "sens_target_at_tau_s", "fpr_target_at_tau_s", "ppv_observed", "ppv_labelshift_true_prev"]].mean().round(3).T)
print(S.groupby(["direction", "strategy"])[["sens", "spec", "abs_sens_gap", "flag_rate"]].mean().round(3).to_string())
print(json.dumps(stats["t0_ci"], indent=0)[:900])
