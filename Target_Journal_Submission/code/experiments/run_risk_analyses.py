"""Revision-round analyses (protocol Amendment 3, post hoc / exploratory; no model is retrained):
 (a) extended B->A test on PTB-XL folds 1-8 + 10 (never seen by B-trained models) incl. per-fold and human-validated-only results;
 (b) joint bootstrap of source-validation threshold selection and target sampling (adds the threshold-estimation variance missing from main CIs);
 (c) T6(k): AdaBN scores + threshold from k labelled target ECGs;
 (d) clinical-consequence table per 1,000 ECGs.
Usage: python experiments/run_risk_analyses.py --mode full"""
import json, os, sys
import numpy as np, pandas as pd, torch
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.data.datasets import Bundle, load_site
from src.models.nets import build
from src.training.train import predict, adabn, get_device
from src.evaluation.metrics import threshold_for_sens, op_metrics
from src.evaluation.strategies import load_logits, strategy_thresholds, K_LIST, N_DRAWS, LABEL_SEED
from src.evaluation import adaptation as ad
from src.statistics.bootstrap import cluster_weights, weighted_metrics

mode = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "full"; out = os.path.join("results", mode); os.makedirs(os.path.join(out, "tables"), exist_ok=True)
SEEDS = (11, 22, 33, 44, 55); dev = get_device(); torch.set_num_threads(int(os.environ.get("NTHREADS", 4))); res = {}
LP = lambda pref, s: os.path.join(out, "logits", f"{pref}_resnet1d_s{s}.npz")
def pct(a): return [float(np.nanpercentile(a, 2.5)), float(np.nanpercentile(a, 97.5))]

# ---------- (a) extended B->A test ----------
b = Bundle("data/cache"); A = load_site("data/cache", "A"); sp = b.split["A"]
ext_idx = np.sort(np.concatenate([sp["train"], sp["test"]])); XA = b.X("A"); yA = b.y("A"); fold = A["fold"]; pid = A["patient_id"]
val_h = pd.read_csv("../../data_raw/ptbxl/ptbxl_database.csv", index_col="ecg_id").validated_by_human.reindex(A["ecg_id"]).values.astype(bool)
Xad = XA[sp["adapt"]]; Xe = XA[ext_idx]; ye = yA[ext_idx]; Z = {}; ZB = {}; tau = {}
for s in SEEDS:
    m = build("resnet1d"); m.load_state_dict(torch.load(os.path.join(out, "checkpoints", f"B2A_resnet1d_s{s}.pt"))); m.to(dev)
    Z[s] = predict(m, Xe, dev); ZB[s] = predict(adabn(m, Xad, dev), Xe, dev); d = load_logits(LP("B2A", s)); tau[s] = strategy_thresholds(d, 0.95)[1]["tau_s"]
    assert np.allclose(predict(m, XA[sp["test"]], dev), d["test_z"], atol=1e-3), "reproduced fold-10 logits differ from released logits"
rng = np.random.RandomState(99); W = cluster_weights(pid[ext_idx], 2000, rng)
def boot(sel, Zd):
    f = np.stack([Zd[s] >= tau[s] for s in SEEDS]); r = {}
    for nm, fn in (("sens", lambda fl: weighted_metrics(W[:, sel], fl[sel], ye[sel])["sens"]), ("spec", lambda fl: weighted_metrics(W[:, sel], fl[sel], ye[sel])["spec"])):
        D = np.mean([fn(fl) for fl in f], 0); pt = np.mean([ (fl[sel] & (ye[sel] == 1)).sum() / (ye[sel] == 1).sum() if nm == "sens" else 1 - (fl[sel] & (ye[sel] == 0)).sum() / (ye[sel] == 0).sum() for fl in f])
        r[nm] = dict(point=float(pt), ci95=pct(D))
    return r
subsets = {"all_folds_1-8_and_10": np.ones(len(ext_idx), bool), "human_validated_only": val_h[ext_idx], "fold10_only(main_test)": fold[ext_idx] == 10, "folds1-8_only": fold[ext_idx] <= 8}
ext = {}
for nm, sel in subsets.items():
    ext[nm] = dict(n=int(sel.sum()), n_pos=int(ye[sel].sum()), T0=boot(sel, Z), T1_adabn=boot(sel, ZB))
perfold = []
for f in range(1, 11):
    if f == 9: continue
    sel = fold[ext_idx] == f
    for lab, Zd in (("T0", Z), ("T1", ZB)):
        se = [((Zd[s][sel] >= tau[s]) & (ye[sel] == 1)).sum() / max((ye[sel] == 1).sum(), 1) for s in SEEDS]
        perfold.append(dict(fold=f, strategy=lab, n=int(sel.sum()), n_pos=int(ye[sel].sum()), sens=float(np.mean(se)), validated_share=float(val_h[ext_idx][sel].mean())))
pd.DataFrame(perfold).to_csv(os.path.join(out, "tables", "table_perfold_B2A.csv"), index=False); res["extended_B2A"] = ext
print(json.dumps({k: (v["n"], v["n_pos"], round(v["T0"]["sens"]["point"], 3), v["T0"]["sens"]["ci95"], round(v["T1_adabn"]["sens"]["point"], 3)) for k, v in ext.items()}, indent=0), flush=True)

# ---------- (b) joint bootstrap incl. threshold selection ----------
def joint(pref, val_groups, test_groups, B=1000, seed=7):
    rng = np.random.RandomState(seed); Ds, Df = [], []; pts = []
    ds = [load_logits(LP(pref, s)) for s in SEEDS]
    uv, iv = np.unique(val_groups, return_inverse=True); ut, it = np.unique(test_groups, return_inverse=True)
    for _ in range(B):
        cv = rng.randint(0, len(uv), len(uv)); idxv = np.concatenate([np.where(iv == c)[0] for c in cv]) if len(uv) < 3000 else None
        if idxv is None:                       # records are own clusters
            idxv = rng.randint(0, len(iv), len(iv))
        wt = np.bincount(rng.randint(0, len(ut), len(ut)), minlength=len(ut))[it].astype(np.float32); se, fp = [], []
        for d in ds:
            tv = threshold_for_sens(d["val_y"][idxv], d["val_z"][idxv], 0.95); fl = d["test_z"] >= tv; y = d["test_y"]
            se.append((wt * (fl & (y == 1))).sum() / (wt * (y == 1)).sum()); fp.append((wt * (fl & (y == 0))).sum() / (wt * (y == 0)).sum())
        Ds.append(np.mean(se)); Df.append(np.mean(fp))
    return dict(sens_ci95=pct(Ds), sens_sd=float(np.std(Ds)), fpr_ci95=pct(Df))
sA = b.split["A"]; sB = b.split["B"]
gA_val = sA["groups"][sA["val"]]; gB_val = np.arange(len(sB["val"]))
gA_te = sA["groups"][sA["test"]]; gB_te = np.arange(len(sB["test"]))
for pref, vg, tg, nm in (("A2B", gA_val, gB_te, "A>B"), ("B2A", gB_val, gA_te, "B>A")):
    d0 = load_logits(LP(pref, 11)); assert len(vg) == len(d0["val_y"]) and len(tg) == len(d0["test_y"]), nm
    res.setdefault("joint_threshold_bootstrap", {})[nm] = joint(pref, vg, tg)
def joint_ext(Zd, B=1000, seed=8):
    rng = np.random.RandomState(seed); ds = [load_logits(LP("B2A", s)) for s in SEEDS]; ut, it = np.unique(pid[ext_idx], return_inverse=True); Ds = []
    for _ in range(B):
        idxv = rng.randint(0, len(gB_val), len(gB_val)); wt = np.bincount(rng.randint(0, len(ut), len(ut)), minlength=len(ut))[it].astype(np.float32); se = []
        for s, d in zip(SEEDS, ds):
            tv = threshold_for_sens(d["val_y"][idxv], d["val_z"][idxv], 0.95); fl = Zd[s] >= tv; se.append((wt * (fl & (ye == 1))).sum() / (wt * (ye == 1)).sum())
        Ds.append(np.mean(se))
    return dict(sens_ci95=pct(Ds), sens_sd=float(np.std(Ds)))
res["joint_threshold_bootstrap"]["B>A_extended_T0"] = joint_ext(Z); res["joint_threshold_bootstrap"]["B>A_extended_T1_adabn"] = joint_ext(ZB)
print(json.dumps(res["joint_threshold_bootstrap"]), flush=True)

# ---------- (c) T6(k): AdaBN + labelled threshold ----------
rows = []
for pref, nm in (("A2B", "A>B"), ("B2A", "B>A")):
    for s in SEEDS:
        d = load_logits(LP(pref, s)); ref = strategy_thresholds(d, 0.95)[1]; rng = np.random.RandomState(LABEL_SEED + s + 1000); ya, za = d["adapt_y"], d["adapt_z_abn"]; y = d["test_y"]
        for k in K_LIST:
            ms = []
            for _ in range(N_DRAWS):
                i = rng.choice(len(ya), k, replace=False); t = ad.labelled_threshold(ya[i], za[i], 0.95, ref["tau_s"]); ms.append(op_metrics(y, d["test_z_abn"], t))
            df = pd.DataFrame(ms); rows.append(dict(direction=nm, seed=s, k=k, abs_gap=float((df.sens - 0.95).abs().mean()), sens=float(df.sens.mean()), spec=float(df.spec.mean())))
t6 = pd.DataFrame(rows).groupby(["direction", "k"])[["abs_gap", "sens", "spec"]].mean().reset_index(); R = pd.read_csv(os.path.join(out, "raw_results.csv"))
t4 = R[R.strategy.str.startswith("T4_k") & (R.model == "resnet1d") & (R.tag.fillna("") == "")].assign(k=lambda x: x.strategy.str[4:].astype(int)).groupby(["direction", "k"]).abs_sens_gap.mean().reset_index().rename(columns={"abs_sens_gap": "T4_abs_gap"})
t4["direction"] = t4.direction.str.replace(">", ">")
t6 = t6.merge(t4, on=["direction", "k"], how="left"); t6.to_csv(os.path.join(out, "tables", "table_T6_adabn_labelled.csv"), index=False); print(t6.round(3).to_string(), flush=True)

# ---------- (d) clinical-consequence table ----------
S = R[(R.model == "resnet1d") & (R.tag.fillna("") == "") & R.strategy.isin(["T0_source_threshold", "T1_adabn", "T2_frm_em", "T5_oracle_labels", "T4_k100"]) & R.direction.isin(["A>B", "B>A"])]
g = S.groupby(["direction", "strategy"])[["sens", "spec"]].mean().reset_index(); rowsc = []
for _, r in g.iterrows():
    for pi in (0.03, float(R[(R.strategy == "DIAG") & (R.direction == r.direction) & (R.model == "resnet1d")].pi_true_test.mean())):
        rowsc.append(dict(direction=r.direction, strategy=r.strategy, prevalence=round(pi, 3), missed_per_1000=1000 * pi * (1 - r.sens), false_alerts_per_1000=1000 * (1 - pi) * (1 - r.spec),
                          alerts_per_1000=1000 * (pi * r.sens + (1 - pi) * (1 - r.spec))))
pd.DataFrame(rowsc).round(1).to_csv(os.path.join(out, "tables", "table_clinical_per1000.csv"), index=False)
json.dump(res, open(os.path.join(out, "risk_analyses.json"), "w"), indent=1); print("done")
