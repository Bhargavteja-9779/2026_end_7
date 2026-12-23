"""Perturbation robustness (test-time, applied to BOTH the unlabeled adaptation pool and the test set; source validation is untouched),
prevalence sweep, and subgroup analysis. All thresholds are derived exactly as in the main analysis."""
import os, numpy as np, pandas as pd, torch
from src.evaluation.strategies import load_logits, strategy_thresholds
from src.evaluation.metrics import op_metrics, discrimination
from src.evaluation import adaptation as ad
from src.models.nets import build
from src.training.train import predict, get_device

NOISE = (0.1, 0.25, 0.5, 1.0)          # sigma of white Gaussian noise added to z-scored signal (SNR = 1/sigma^2: 20, 12, 6, 0 dB)
WANDER = (0.5, 1.0)                    # amplitude (z-units) of 0.3 Hz baseline wander, random phase
LEADS = {"lead_I_only": [0], "lead_II_only": [1], "limb_leads_only": [0, 1, 2, 3, 4, 5]}
STRATS = ("T0_source_threshold", "T2_frm_em", "T2_frm_hdy", "T5_oracle_labels")

def perturb(X, kind, level, seed=2026):
    rs = np.random.RandomState(seed); X = X.copy()
    if kind == "noise":
        X += (level * rs.randn(*X.shape)).astype(np.float32)
    elif kind == "wander":
        t = np.arange(X.shape[-1]) / 100.0; ph = rs.uniform(0, 2 * np.pi, (len(X), 1, 1))
        X += (level * np.sin(2 * np.pi * 0.3 * t[None, None] + ph)).astype(np.float32)
    elif kind == "leads":
        keep = LEADS[level]; m = np.zeros(12, bool); m[keep] = True; X[:, ~m] = 0.0
    return X

def robustness_table(bundle, direction, seed, model_name, out_dir, target=0.95, tag=""):
    """Uses the checkpoint of `<direction>_<model><tag>_s<seed>` and the saved clean logits for source-validation thresholds."""
    name = f"{direction.replace('>', '2')}_{model_name}{tag}_s{seed}"
    d0 = load_logits(os.path.join(out_dir, "logits", name + ".npz"))
    model = build(model_name); model.load_state_dict(torch.load(os.path.join(out_dir, "checkpoints", name + ".pt"))); dev = get_device(); model.to(dev)
    from src.data.datasets import direction_parts
    parts = direction_parts(bundle, direction)
    Xa, ya, _ = bundle.get(*parts["adapt"]); Xt, yt, _ = bundle.get(*parts["test"])
    rows = []
    conds = [("clean", 0)] + [("noise", l) for l in NOISE] + [("wander", l) for l in WANDER] + [("leads", k) for k in LEADS]
    for kind, level in conds:
        Xa_p = Xa if kind == "clean" else perturb(Xa, kind, level); Xt_p = Xt if kind == "clean" else perturb(Xt, kind, level)
        d = dict(val_y=d0["val_y"], val_z=d0["val_z"], adapt_y=ya, adapt_z=predict(model, Xa_p, dev), test_y=yt, test_z=predict(model, Xt_p, dev))
        th, ref = strategy_thresholds(d, target)
        disc = discrimination(yt, d["test_z"])
        for s in STRATS:
            if s not in th: continue
            t, zk, info = th[s]; m = op_metrics(yt, d[zk], t)
            rows.append(dict(direction=direction, model=model_name, tag=tag, seed=seed, perturbation=kind, level=str(level), strategy=s,
                             auroc=disc["auroc"], auprc=disc["auprc"], sens=m["sens"], spec=m["spec"], ppv=m["ppv"], flag_rate=m["flag_rate"], abs_sens_gap=abs(m["sens"] - target)))
    return rows

def prevalence_sweep(logit_path, prevalences=(0.01, 0.03, 0.075, 0.15, 0.30), target=0.95, n_boot=200, seed=5):
    """Resample the test set to a chosen prevalence (bootstrap with replacement within class) and compare observed PPV at the source
    threshold with the PPV a pure prior shift would predict from source validation sens/FPR. Pure-prior-shift sanity check."""
    d = load_logits(logit_path); th, ref = strategy_thresholds(d, target); t = ref["tau_s"]
    y, z = d["test_y"], d["test_z"]; pos = np.where(y == 1)[0]; neg = np.where(y == 0)[0]; rs = np.random.RandomState(seed); rows = []
    N = 5000
    for pi in prevalences:
        ppvs = []
        for _ in range(n_boot):
            npos = rs.binomial(N, pi); idx = np.concatenate([rs.choice(pos, npos), rs.choice(neg, N - npos)])
            m = op_metrics(y[idx], z[idx], t); ppvs.append(m["ppv"])
        meta = d["meta"]
        rows.append(dict(direction=meta["direction"], model=meta["model"], tag=meta["tag"], seed=meta["seed"], prevalence=pi,
                         ppv_observed=float(np.nanmean(ppvs)), ppv_pred_labelshift=ad.label_shift_ppv(pi, ref["sens_s"], ref["fpr_s"])))
    return rows

def subgroup_table(logit_path, cache_dir, target=0.95):
    """Sensitivity/specificity/PPV at each strategy's threshold within subgroups of the target test set."""
    from src.data.datasets import load_site
    d = load_logits(logit_path); meta = d["meta"]; site = meta["direction"].split(">")[1]
    S = load_site(cache_dir, site); idx = d["test_idx"]; y = d["test_y"]
    th, ref = strategy_thresholds(d, target); rows = []
    sub = {"all": np.ones(len(y), bool)}
    sub["AF (incl. AF+flutter)"] = (S["y_af"][idx] == 1); sub["flutter without AF"] = (S["y_fl"][idx] == 1) & (S["y_af"][idx] == 0)
    if site == "A":
        age = S["age"][idx].astype(float); sex = S["sex"][idx]
        sub.update({"age<65": age < 65, "age>=65": age >= 65, "female": sex == 0, "male": sex == 1})
    else:
        age = pd.to_numeric(pd.Series(S["age"][idx]), errors="coerce").values; sex = S["sex"][idx]
        flat_pre = (np.asarray(__import__("numpy").load(os.path.join(cache_dir, "chapman_100hz.npz"), allow_pickle=True)["X"][idx], np.float32).std(2)[:, 6:] < 1e-6).all(1)
        sub.update({"age<65": age < 65, "age>=65": age >= 65, "female": sex == "Female", "male": sex == "Male", "no precordial leads": flat_pre, "with precordial leads": ~flat_pre})
    for g, m in sub.items():
        for s in ("T0_source_threshold", "T2_frm_em", "T2_frm_hdy", "T5_oracle_labels"):
            if s not in th or m.sum() < 5: continue
            t, zk, _ = th[s]; mm = op_metrics(y[m], d[zk][m], t)
            rows.append(dict(direction=meta["direction"], model=meta["model"], tag=meta["tag"], seed=meta["seed"], subgroup=g, n=int(m.sum()),
                             n_pos=int(y[m].sum()), strategy=s, sens=mm["sens"], spec=mm["spec"], flag_rate=mm["flag_rate"]))
    return rows
