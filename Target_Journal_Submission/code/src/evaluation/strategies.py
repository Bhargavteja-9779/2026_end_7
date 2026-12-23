"""Apply every pre-specified deployment strategy to exported logits and return a long table (one row per strategy)."""
import glob, json, os
import numpy as np, pandas as pd
from src.evaluation.metrics import sigmoid, threshold_for_sens, op_metrics, discrimination, ece, confusion
from src.evaluation import adaptation as ad

K_LIST = (10, 25, 50, 100, 250, 500, 1000)
N_DRAWS = 200
LABEL_SEED = 777

def load_logits(path):
    d = np.load(path, allow_pickle=True); out = {k: d[k] for k in d.files if k != "meta"}
    out["meta"] = json.loads(str(d["meta"])); return out

def strategy_thresholds(d, target=0.95, abn=False):
    """Everything derived without target-test data. Returns dict name -> (threshold, score_key, info)."""
    yv, zv = d["val_y"], d["val_z"]
    T = ad.fit_temperature(yv, zv); pi_s = yv.mean()
    tau_s = threshold_for_sens(yv, zv, target)
    m = op_metrics(yv, zv, tau_s); sens_s, fpr_s = m["sens"], 1 - m["spec"]
    p_val = sigmoid(zv / T)
    res = {"T0_source_threshold": (tau_s, "test_z", dict(pi_hat=np.nan))}
    res["T1_adabn"] = (tau_s, "test_z_abn", dict(pi_hat=np.nan)) if "test_z_abn" in d else None
    if "adapt_z" not in d:
        return {k: v for k, v in res.items() if v is not None}, dict(T=T, pi_s=pi_s, tau_s=tau_s, sens_s=sens_s, fpr_s=fpr_s)
    ya = d["adapt_y"]
    for variant, zk, tk, tag in (("T2", "adapt_z", "test_z", ""), ("T3", "adapt_z_abn", "test_z_abn", "adabn_")):
        if zk not in d: continue           # AdaBN variants exist only for networks with BatchNorm
        za = d[zk]; pa = sigmoid(za / T)
        flag_rate = (za >= tau_s).mean()
        est = {"em": ad.em_prevalence(pa, pi_s),
               "hdy": ad.hdy_prevalence(pa, p_val[yv == 1], p_val[yv == 0]),
               "bbse": ad.bbse_prevalence(flag_rate, sens_s, fpr_s)}
        if variant == "T2": est["oracle"] = float(ya.mean())          # ablation only: uses adaptation-pool labels
        for en, pi_hat in est.items():
            t, r = ad.frm_threshold(za, pi_hat, sens_s, fpr_s)
            res[f"{variant}_{tag}frm_{en}"] = (t, tk, dict(pi_hat=pi_hat, flag_target=r))
    ref = dict(T=T, pi_s=pi_s, tau_s=tau_s, sens_s=sens_s, fpr_s=fpr_s, pi_adapt_true=float(ya.mean()))
    res["T5_oracle_labels"] = (threshold_for_sens(ya, d["adapt_z"], target), "test_z", dict(pi_hat=float(ya.mean())))
    return {k: v for k, v in res.items() if v is not None}, ref

def evaluate_row(y, z, t):
    m = op_metrics(y, z, t); return m

def run_seed(path, target=0.95, with_budget=True):
    d = load_logits(path); meta = d["meta"]
    rows = []
    ref_cols = dict(direction=meta["direction"], model=meta["model"], seed=meta["seed"], tag=meta["tag"], target_sens=target)
    th, ref = strategy_thresholds(d, target)
    y = d["test_y"]; pi_true = float(y.mean())
    for name, (t, zk, info) in th.items():
        m = evaluate_row(y, d[zk], t)
        rows.append({**ref_cols, "strategy": name, "threshold": t, "pi_hat": info.get("pi_hat", np.nan), "pi_true_test": pi_true,
                     "abs_sens_gap": abs(m["sens"] - target), "sens_shortfall": max(target - m["sens"], 0), **m})
    # label-budget strategies (T4): draws from the adaptation pool, original scoring model
    if with_budget and "adapt_y" in d:
        rng = np.random.RandomState(LABEL_SEED + meta["seed"])
        ya, za = d["adapt_y"], d["adapt_z"]
        for k in K_LIST:
            if k > len(ya): continue
            ms = []
            for _ in range(N_DRAWS):
                idx = rng.choice(len(ya), k, replace=False)
                t = ad.labelled_threshold(ya[idx], za[idx], target, ref["tau_s"])
                ms.append({**op_metrics(y, d["test_z"], t), "threshold": t, "has_pos": int(ya[idx].sum() >= 1)})
            df = pd.DataFrame(ms)
            rows.append({**ref_cols, "strategy": f"T4_k{k}", "threshold": df.threshold.median(), "pi_hat": np.nan, "pi_true_test": pi_true,
                         "abs_sens_gap": (df.sens - target).abs().mean(), "sens_shortfall": (target - df.sens).clip(lower=0).mean(),
                         **{c: df[c].mean() for c in ("sens", "spec", "ppv", "npv", "flag_rate")},
                         "tp": np.nan, "fp": np.nan, "fn": np.nan, "tn": np.nan,
                         "sens_sd_over_draws": df.sens.std(), "frac_draws_without_positive": 1 - df.has_pos.mean(),
                         "abs_sens_gap_median": (df.sens - target).abs().median(), "abs_sens_gap_p90": (df.sens - target).abs().quantile(.9)})
    # discrimination / calibration / label-shift model diagnostics
    T = ref["T"]; diag = dict(**ref_cols, strategy="DIAG", temperature=T, pi_source_val=ref["pi_s"], sens_source_val=ref["sens_s"],
                              fpr_source_val=ref["fpr_s"], tau_source=ref["tau_s"], pi_true_test=pi_true,
                              params=meta["params"], macs=meta["macs"], latency_ms=meta["latency_ms_cpu_b1"], train_sec=meta["train_sec"])
    diag.update({f"val_{k}": v for k, v in discrimination(d["val_y"], d["val_z"]).items()})
    diag.update({f"target_{k}": v for k, v in discrimination(y, d["test_z"]).items()})
    if "test_z_abn" in d: diag.update({f"target_abn_{k}": v for k, v in discrimination(y, d["test_z_abn"]).items()})
    if "internal_test_y" in d: diag.update({f"internal_{k}": v for k, v in discrimination(d["internal_test_y"], d["internal_test_z"]).items()})
    pt = sigmoid(d["test_z"] / T); diag["ece_target"] = ece(y, pt); diag["brier_target"] = float(((pt - y) ** 2).mean())
    mt = op_metrics(y, d["test_z"], ref["tau_s"])
    diag["ppv_observed"] = mt["ppv"]
    diag["ppv_labelshift_true_prev"] = ad.label_shift_ppv(pi_true, ref["sens_s"], ref["fpr_s"])
    diag["ppv_labelshift_err"] = diag["ppv_labelshift_true_prev"] - mt["ppv"] if not np.isnan(mt["ppv"]) else np.nan
    diag["sens_target_at_tau_s"] = mt["sens"]; diag["fpr_target_at_tau_s"] = 1 - mt["spec"]
    # decomposition: sensitivity/FPR at tau_s, source->target
    rows.append(diag)
    return rows

def run_all(logit_dir, target=0.95, pattern="*.npz"):
    rows = []
    for p in sorted(glob.glob(os.path.join(logit_dir, pattern))):
        rows += run_seed(p, target)
    return pd.DataFrame(rows)
