"""Aggregate logits -> raw_results.csv, statistics.json, metrics.json, tables/*.csv|md, figures/*.png. Every manuscript number is read from these files."""
import argparse, glob, json, os, sys, yaml
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, pandas as pd
from src.evaluation.strategies import run_all, load_logits
from src.statistics.bootstrap import compare, holm, flags_for, mcnemar_flags, t0_ci_and_ppv_error
from src.data.datasets import Bundle
from src.visualization import plots as P

def ms(x, f="{:.3f}", pct=False):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) == 0: return "–"
    k = 100 if pct else 1
    return (f"{x.mean()*k:.1f} ± {x.std(ddof=1)*k:.1f}" if len(x) > 1 else f"{x.mean()*k:.1f}") if pct else ((f + " ± " + f).format(x.mean(), x.std(ddof=1)) if len(x) > 1 else f.format(x.mean()))

def md(df, path):
    cols = list(df.columns); lines = ["| " + " | ".join(map(str, cols)) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, r in df.iterrows(): lines.append("| " + " | ".join(str(r[c]) for c in cols) + " |")
    open(path, "w").write("\n".join(lines) + "\n")

def save(df, out, name):
    os.makedirs(os.path.join(out, "tables"), exist_ok=True); df.to_csv(os.path.join(out, "tables", name + ".csv"), index=False); md(df, os.path.join(out, "tables", name + ".md"))

def main(mode, cfg_path="config/default.yaml", skip_extra=False):
    cfg = yaml.safe_load(open(cfg_path)); m = cfg["modes"][mode]; out = os.path.join(cfg["paths"]["results"], mode); target = cfg["sensitivity_target"]
    df = run_all(os.path.join(out, "logits"), target); df.to_csv(os.path.join(out, "raw_results.csv"), index=False)
    D = df[df.strategy == "DIAG"]; S = df[df.strategy != "DIAG"]; metrics = {}
    # ---- Table: discrimination
    rows = []
    for (d, mod, tag), g in D.groupby(["direction", "model", "tag"]):
        rows.append({"Direction": P.DIRS[d], "Model": mod + tag, "n seeds": len(g), "AUROC source-val": ms(g.val_auroc), "AUROC target": ms(g.target_auroc), "AUPRC target": ms(g.target_auprc),
                     "AUROC target AdaBN": ms(g.get("target_abn_auroc", pd.Series([np.nan]))), "ECE target": ms(g.ece_target)})
    save(pd.DataFrame(rows), out, "table_discrimination")
    # ---- Table: operating point transport
    rows = []
    for (d, mod, tag), g in D.groupby(["direction", "model", "tag"]):
        if tag != "" or d not in ("A>B", "B>A"): continue
        rows.append({"Direction": P.DIRS[d], "Model": mod, "Sens source-val": ms(g.sens_source_val, pct=True), "Sens target": ms(g.sens_target_at_tau_s, pct=True), "FPR source-val": ms(g.fpr_source_val, pct=True),
                     "FPR target": ms(g.fpr_target_at_tau_s, pct=True), "PPV target (observed)": ms(g.ppv_observed, pct=True), "PPV label-shift model (true π)": ms(g.ppv_labelshift_true_prev, pct=True),
                     "PPV error (pp)": ms(g.ppv_labelshift_err, pct=True), "π source-val": ms(g.pi_source_val, pct=True), "π target test": ms(g.pi_true_test, pct=True)})
    save(pd.DataFrame(rows), out, "table_operating_point")
    # ---- Table: strategies
    rows = []; names = [("T0_source_threshold", "T0 source threshold"), ("T1_adabn", "T1 AdaBN"), ("T2_frm_em", "T2 FRM (EM)"), ("T2_frm_hdy", "T2 FRM (HDy)"), ("T2_frm_bbse", "T2 FRM (BBSE)"),
                        ("T2_frm_oracle", "T2 FRM (oracle π; ablation)"), ("T3_adabn_frm_em", "T3 AdaBN + FRM (EM)"), ("T3_adabn_frm_hdy", "T3 AdaBN + FRM (HDy)"), ("T5_oracle_labels", "T5 full-pool labelled threshold")]
    for d in ("A>B", "B>A"):
        for mod in ("resnet1d", "hrv_hgb", "hrv_lr", "tinycnn", "inception"):
            for s, lab in names:
                g = S[(S.direction == d) & (S.model == mod) & (S.tag == "") & (S.strategy == s)]
                if g.empty: continue
                rows.append({"Direction": P.DIRS[d], "Model": mod, "Strategy": lab, "π̂ (%)": ms(g.pi_hat, pct=True) if g.pi_hat.notna().any() else "–", "Sens (%)": ms(g.sens, pct=True), "Spec (%)": ms(g.spec, pct=True),
                             "PPV (%)": ms(g.ppv, pct=True), "Flag rate (%)": ms(g.flag_rate, pct=True), "|Sens−0.95| (pp)": ms(g.abs_sens_gap, pct=True)})
    save(pd.DataFrame(rows), out, "table_strategies")
    # ---- Table: label budget
    rows = []
    for d in ("A>B", "B>A"):
        for mod in ("resnet1d",):
            for s in sorted(S[S.strategy.str.startswith("T4_k")].strategy.unique(), key=lambda z: int(z[4:])):
                g = S[(S.direction == d) & (S.model == mod) & (S.tag == "") & (S.strategy == s)]
                if g.empty: continue
                rows.append({"Direction": P.DIRS[d], "k labelled ECGs": int(s[4:]), "Sens (%)": ms(g.sens, pct=True), "Mean |gap| (pp)": ms(g.abs_sens_gap, pct=True), "90th pct |gap| (pp)": ms(g.abs_sens_gap_p90, pct=True),
                             "Draws with no positive (%)": ms(g.frac_draws_without_positive, pct=True), "Spec (%)": ms(g.spec, pct=True)})
    save(pd.DataFrame(rows), out, "table_label_budget")
    # k* : smallest k whose mean |gap| is below T2_frm_em's mean |gap| (per direction)
    kstar = {}
    for d in ("A>B", "B>A"):
        t2 = S[(S.direction == d) & (S.model == "resnet1d") & (S.tag == "") & (S.strategy == "T2_frm_em")].abs_sens_gap.mean()
        g = S[(S.direction == d) & (S.model == "resnet1d") & (S.tag == "") & S.strategy.str.startswith("T4_k")].copy()
        if g.empty: continue
        g["k"] = g.strategy.str[4:].astype(int); a = g.groupby("k").abs_sens_gap.mean(); ok = a[a < t2]
        kstar[d] = dict(t2_frm_em_gap=float(t2), k_star=int(ok.index.min()) if len(ok) else None, gap_by_k={int(k): float(v) for k, v in a.items()})
    metrics["k_star"] = kstar
    # ---- Table: ablations / secondary label / other models (T0 and T2_em for each variant)
    rows = []
    variants = [("resnet1d", "", "Full model"), ("resnet1d", "_nonorm", "− per-record z-score"), ("resnet1d", "_frac50", "50 % training data"), ("resnet1d", "_frac25", "25 % training data"),
                ("resnet1d", "_af", "AF-only label (secondary analysis)"), ("resnet1d", "_noprec", "− B records without precordial leads"), ("tinycnn", "", "TinyCNN"), ("inception", "", "Inception-lite"), ("hrv_hgb", "", "RR features + GBM"), ("hrv_lr", "", "RR features + LR")]
    for d in ("A>B", "B>A"):
        for mod, tag, lab in variants:
            g = D[(D.direction == d) & (D.model == mod) & (D.tag == tag)]
            if g.empty: continue
            sg = lambda s, c: S[(S.direction == d) & (S.model == mod) & (S.tag == tag) & (S.strategy == s)][c]
            rows.append({"Direction": P.DIRS[d], "Variant": lab, "n": len(g), "AUROC target": ms(g.target_auroc), "AUPRC target": ms(g.target_auprc), "Sens T0 (%)": ms(sg("T0_source_threshold", "sens"), pct=True),
                         "FPR T0 (%)": ms(1 - sg("T0_source_threshold", "spec"), pct=True), "|gap| T0 (pp)": ms(sg("T0_source_threshold", "abs_sens_gap"), pct=True), "|gap| T2-EM (pp)": ms(sg("T2_frm_em", "abs_sens_gap"), pct=True),
                         "|gap| T2-HDy (pp)": ms(sg("T2_frm_hdy", "abs_sens_gap"), pct=True), "π̂ EM (%)": ms(sg("T2_frm_em", "pi_hat"), pct=True), "π̂ HDy (%)": ms(sg("T2_frm_hdy", "pi_hat"), pct=True), "π true (%)": ms(sg("T0_source_threshold", "pi_true_test"), pct=True)})
    save(pd.DataFrame(rows), out, "table_variants")
    # ---- Table: efficiency
    rows = []
    for mod, g in D[D.tag == ""].groupby("model"):
        rows.append({"Model": mod, "Parameters": int(g.params.mean()), "MACs/ECG (M)": f"{g.macs.mean()/1e6:.1f}", "CPU latency b=1 (ms)": ms(g.latency_ms, "{:.2f}"), "Train time/model (s)": ms(g.train_sec, "{:.0f}")})
    save(pd.DataFrame(rows), out, "table_efficiency")
    # ---- Statistics (paired cluster bootstrap)
    stats = {"protocol": "paired cluster bootstrap over test records (patients for PTB-XL), delta averaged over seeds inside each replicate", "B": m["bootstrap"], "tests": {}}
    bundle = Bundle(cfg["paths"]["cache"], label="afafl"); bundle = bundle.subsample(m["subset"]) if m["subset"] else bundle
    comps = [("T2_frm_em", "T0_source_threshold"), ("T2_frm_hdy", "T0_source_threshold"), ("T1_adabn", "T0_source_threshold"), ("T3_adabn_frm_em", "T0_source_threshold"), ("T5_oracle_labels", "T0_source_threshold"),
             ("T2_frm_em", "T5_oracle_labels")]
    pv = []; keys = []
    for d, site in (("A>B", "B"), ("B>A", "A")):
        paths = sorted(glob.glob(os.path.join(out, "logits", f"{d.replace('>', '2')}_resnet1d_s*.npz")))
        if not paths: continue
        r = compare(paths, bundle.split[site]["groups"], comps, target, B=m["bootstrap"]); stats["tests"][d] = r
        for k in r:
            if k.startswith(("T2_frm_em__minus__T0", "T2_frm_hdy__minus__T0", "T1_adabn", "T3_adabn")): pv.append(r[k]["abs_sens_gap"]["p"]); keys.append((d, k))
        fl, y, _ = flags_for(paths[0], target); stats["tests"][d]["mcnemar_seed_" + os.path.basename(paths[0]).split("_s")[-1][:-4]] = {
            "T2_frm_em_vs_T0": mcnemar_flags(fl["T2_frm_em"], fl["T0_source_threshold"], y), "T1_adabn_vs_T0": mcnemar_flags(fl["T1_adabn"], fl["T0_source_threshold"], y)}
    if pv:
        adj = holm(pv); stats["holm_family"] = [dict(direction=d, comparison=k, p_raw=p, p_holm=float(a)) for (d, k), p, a in zip(keys, pv, adj)]
    stats["t0_ci"] = {}
    for d, site in (("A>B", "B"), ("B>A", "A"), ("A>A", "A"), ("B>B", "B")):
        paths = sorted(glob.glob(os.path.join(out, "logits", f"{d.replace('>', '2')}_resnet1d_s*.npz")))
        if paths: stats["t0_ci"][d] = t0_ci_and_ppv_error(paths, bundle.split[site]["groups"], target, B=m["bootstrap"])
    json.dump(stats, open(os.path.join(out, "statistics.json"), "w"), indent=1)
    # ---- metrics.json (compact machine-readable summary used by the manuscript builder)
    metrics["by_direction_model"] = {}
    for (d, mod, tag), g in D.groupby(["direction", "model", "tag"]):
        key = f"{d}|{mod}{tag}"; e = {c: [float(np.nanmean(g[c])), float(np.nanstd(g[c], ddof=1)) if len(g) > 1 else 0.0] for c in g.columns if g[c].dtype.kind == "f"}; e["n_seeds"] = int(len(g)); metrics["by_direction_model"][key] = e
    metrics["strategies"] = {}
    for (d, mod, tag, s), g in S.groupby(["direction", "model", "tag", "strategy"]):
        metrics["strategies"][f"{d}|{mod}{tag}|{s}"] = {c: [float(np.nanmean(g[c])), float(np.nanstd(g[c], ddof=1)) if len(g) > 1 else 0.0] for c in ("sens", "spec", "ppv", "flag_rate", "abs_sens_gap", "pi_hat", "threshold") if c in g}
    json.dump(metrics, open(os.path.join(out, "metrics.json"), "w"), indent=1)
    # ---- extra analyses
    if not skip_extra:
        from src.evaluation.robustness import prevalence_sweep, subgroup_table
        sw = pd.DataFrame([r for p in sorted(glob.glob(os.path.join(out, "logits", "*_resnet1d_s*.npz"))) if os.path.basename(p).split("_")[1] == "resnet1d" for r in prevalence_sweep(p)])
        sw.to_csv(os.path.join(out, "prevalence_sweep.csv"), index=False)
        sg = pd.DataFrame([r for p in sorted(glob.glob(os.path.join(out, "logits", "*2*_resnet1d_s*.npz"))) if os.path.basename(p).split("_")[1] == "resnet1d" and p.split("/")[-1][0] != p.split("/")[-1][2] for r in subgroup_table(p, cfg["paths"]["cache"], target)])
        sg.to_csv(os.path.join(out, "subgroups_raw.csv"), index=False)
        if len(sg):
            a = sg.groupby(["direction", "subgroup", "strategy"]).agg(n=("n", "first"), n_pos=("n_pos", "first"), sens=("sens", "mean"), sens_sd=("sens", "std"), spec=("spec", "mean"), flag_rate=("flag_rate", "mean")).reset_index().round(4)
            save(a, out, "table_subgroups")
        rp = os.path.join(out, "robustness.csv")
        if os.path.exists(rp):
            rob = pd.read_csv(rp); rob["tag"] = rob["tag"].fillna(""); rob["level"] = rob["level"].astype(str); a = rob.groupby(["direction", "perturbation", "level", "strategy"]).agg(auroc=("auroc", "mean"), sens=("sens", "mean"), spec=("spec", "mean"), ppv=("ppv", "mean"), abs_sens_gap=("abs_sens_gap", "mean")).reset_index().round(4)
            save(a, out, "table_robustness"); P.fig_robustness(rob, os.path.join(out, "figures", "fig_robustness.png"))
        P.fig_prevalence(sw, os.path.join(out, "figures", "fig_prevalence_sweep.png"))
    # ---- figures
    fd = os.path.join(out, "figures"); aud = json.load(open(os.path.join(out, "leakage_audit.json"))) if os.path.exists(os.path.join(out, "leakage_audit.json")) else None
    P.fig_workflow(os.path.join(fd, "fig_workflow.png"))
    if aud: P.fig_dataset({**aud["composition"], "B_prev_by_idblock": aud["B_prevalence_by_record_id_decile"]}, os.path.join(fd, "fig_dataset.png"))
    P.fig_curves(out, os.path.join(fd, "fig_roc_pr.png")); P.fig_transfer(df, os.path.join(fd, "fig_transfer.png")); P.fig_strategies(df, stats, os.path.join(fd, "fig_strategies.png"))
    P.fig_budget(df, os.path.join(fd, "fig_label_budget.png")); P.fig_ablation(df, os.path.join(fd, "fig_variants.png")); P.fig_efficiency(df, os.path.join(fd, "fig_efficiency.png")); P.fig_training(out, os.path.join(fd, "fig_training.png"))
    cp = [os.path.join(out, "logits", f"{d}_resnet1d_s{cfg['modes'][mode]['seeds_main'][0]}.npz") for d in ("A2B", "B2A")]
    if all(os.path.exists(p) for p in cp): P.fig_confusion(cp, os.path.join(fd, "fig_confusion.png"))
    print("report written to", out)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--mode", default="quick"); ap.add_argument("--skip-extra", action="store_true"); a = ap.parse_args(); main(a.mode, skip_extra=a.skip_extra)
