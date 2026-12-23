"""Publication figures, all generated from results files (no hand-entered numbers). Palette: validated categorical slots 1-3 (+ markers/linestyles
as secondary encoding so identity never relies on colour alone)."""
import json, os, numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from sklearn.metrics import roc_curve, precision_recall_curve

C = dict(blue="#257de0", orange="#f47230", aqua="#00b894", yellow="#f2a600", magenta="#ee7fac", violet="#6a4ce2", red="#ec4647", ink="#191919", mute="#666666", grid="#e4e4e4")
plt.rcParams.update({"font.size": 8.5, "axes.edgecolor": C["mute"], "axes.labelcolor": C["ink"], "xtick.color": C["ink"], "ytick.color": C["ink"], "text.color": C["ink"],
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": C["grid"], "grid.linewidth": 0.6, "axes.axisbelow": True,
                     "figure.dpi": 100, "savefig.dpi": 300, "legend.frameon": False, "font.family": "DejaVu Sans"})
DIRS = {"A>B": "PTB-XL → Chapman/Ningbo", "B>A": "Chapman/Ningbo → PTB-XL", "A>A": "PTB-XL → PTB-XL (internal)", "B>B": "Chapman/Ningbo (internal)"}

def _save(fig, path):
    os.makedirs(os.path.dirname(path), exist_ok=True); fig.savefig(path, bbox_inches="tight"); plt.close(fig)

def fig_workflow(path):
    fig, ax = plt.subplots(figsize=(7.4, 3.0)); ax.axis("off"); ax.set_xlim(0, 100); ax.set_ylim(0, 44)
    def box(x, y, w, h, t, c=C["blue"]):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2", fc="white", ec=c, lw=1.4)); ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=6.6, linespacing=1.35)
    def arr(x0, y0, x1, y1): ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=C["mute"], lw=1.1, shrinkA=0, shrinkB=0))
    W = 23.5
    box(0.5, 26, W, 14, "Source site\n12-lead ECGs (100 Hz)\nwith rhythm labels", C["blue"]); box(27, 26, W, 14, "Source-only detector\nResNet-1D and\nRR-feature baselines", C["blue"])
    box(53.5, 26, W, 14, "Operating point τₛ\non source validation\n(sensitivity ≥ 0.95)", C["blue"])
    box(0.5, 4, W, 14, "Target site: unlabelled\nadaptation pool\n(labels hidden)", C["orange"]); box(27, 4, W, 14, "Label-free repair\nAdaBN and flag-rate\nmatching (FRM)", C["orange"])
    box(53.5, 4, W, 14, "Estimate prevalence π̂\n(EM, HDy, BBSE); τₜ: flag rate\n= π̂·Se + (1−π̂)·FPR", C["orange"])
    box(81, 15, 18.5, 14, "Disjoint target test\nSe, Sp, PPV, flag rate\nbootstrap, McNemar", C["aqua"])
    arr(24.3, 33, 26.7, 33); arr(50.8, 33, 53.2, 33); arr(24.3, 11, 26.7, 11); arr(50.8, 11, 53.2, 11); arr(77.3, 33, 80.7, 25); arr(77.3, 11, 80.7, 19); arr(38.7, 25.7, 38.7, 18.3)
    _save(fig, path)

def fig_dataset(raw, path):
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.6)); d = raw
    ax = axs[0]; x = np.arange(2); w = 0.35
    ax.bar(x - w / 2, [d["A_prev_af"], d["B_prev_af"]], w, color=C["blue"], label="AF"); ax.bar(x + w / 2, [d["A_prev_fl"], d["B_prev_fl"]], w, color=C["orange"], hatch="///", ec="white", label="Flutter (no AF)")
    ax.set_xticks(x); ax.set_xticklabels(["PTB-XL (A)", "Chapman/Ningbo (B)"]); ax.set_ylabel("Prevalence in site"); ax.legend(); ax.set_title("Positive-class composition", fontsize=9, loc="left")
    ax = axs[1]; ax.bar(range(10), d["B_prev_by_idblock"], color=C["aqua"]); ax.set_xlabel("Record-ID decile (Chapman/Ningbo)"); ax.set_ylabel("AF/AFL prevalence"); ax.set_title("B is label-ordered by record ID", fontsize=9, loc="left")
    fig.tight_layout(); _save(fig, path)

def fig_curves(logit_dir, path, model="resnet1d", dirs=("A>B", "B>A")):
    from src.evaluation.strategies import load_logits
    fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.6)); cols = [C["blue"], C["orange"]]
    for r, kind in enumerate(("roc", "pr")):
        for c, d in enumerate(dirs):
            ax = axs[r, c]
            for j, (part, lab, ls) in enumerate((("internal_test", "same site (source test)", "--"), ("test", "target site", "-"))):
                ys, zs = [], []
                import glob
                for p in sorted(glob.glob(os.path.join(logit_dir, "logits", f"{d.replace('>', '2')}_{model}_s*.npz"))):
                    L = load_logits(p)
                    if f"{part}_y" in L: ys.append(L[f"{part}_y"]); zs.append(L[f"{part}_z"])
                if not ys: continue
                y = ys[0]; z = np.mean(zs, 0)
                if kind == "roc": f, t, _ = roc_curve(y, z); ax.plot(f, t, ls, color=cols[j], lw=1.6, label=lab); ax.plot([0, 1], [0, 1], color=C["grid"], lw=0.8)
                else: p_, r_, _ = precision_recall_curve(y, z); ax.plot(r_, p_, ls, color=cols[j], lw=1.6, label=lab)
            ax.set_title(f"{DIRS[d]}", fontsize=8.5, loc="left"); ax.set_xlabel("False-positive rate" if kind == "roc" else "Recall"); ax.set_ylabel("Sensitivity" if kind == "roc" else "Precision")
            if r == 0 and c == 0: ax.legend(loc="lower right")
    fig.tight_layout(); _save(fig, path)

def fig_transfer(df, path, model="resnet1d"):
    """Sensitivity & false-positive rate at the source-selected threshold: source validation vs target."""
    D = df[(df.strategy == "DIAG") & (df.model == model) & (df.tag == "") & df.direction.isin(["A>B", "B>A"])]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.8))
    for ax, (m_s, m_t, lab) in zip(axs, (("sens_source_val", "sens_target_at_tau_s", "Sensitivity at τₛ"), ("fpr_source_val", "fpr_target_at_tau_s", "False-positive rate at τₛ"))):
        for i, d in enumerate(["A>B", "B>A"]):
            g = D[D.direction == d]; xs = np.array([0, 1]) + (i - 0.5) * 0.18
            for _, row in g.iterrows(): ax.plot(xs, [row[m_s], row[m_t]], "-", color=[C["blue"], C["orange"]][i], alpha=0.25, lw=1)
            ax.errorbar(xs, [g[m_s].mean(), g[m_t].mean()], yerr=[g[m_s].std(), g[m_t].std()], fmt=["o", "s"][i] + "-", color=[C["blue"], C["orange"]][i], ms=5, lw=1.6, capsize=2.5, label=DIRS[d])
        ax.set_xticks([0, 1]); ax.set_xticklabels(["source validation", "target test"]); ax.set_ylabel(lab); ax.set_xlim(-0.5, 1.5)
        if lab.startswith("Sens"): ax.axhline(0.95, color=C["mute"], ls=":", lw=1); ax.legend(loc="lower left")
    fig.tight_layout(); _save(fig, path)

def fig_strategies(df, boot, path, model="resnet1d"):
    names = [("T0_source_threshold", "T0 source τₛ"), ("T1_adabn", "T1 AdaBN"), ("T2_frm_em", "T2 FRM-EM"), ("T2_frm_hdy", "T2 FRM-HDy"), ("T3_adabn_frm_em", "T3 AdaBN+FRM-EM"), ("T5_oracle_labels", "T5 full-pool labels")]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=True)
    for ax, d in zip(axs, ["A>B", "B>A"]):
        g = df[(df.direction == d) & (df.model == model) & (df.tag == "")]
        for i, (s, lab) in enumerate(names):
            v = g[g.strategy == s].abs_sens_gap.values
            if len(v) == 0: continue
            ax.bar(i, v.mean() * 100, color=C["blue"] if s != "T5_oracle_labels" else C["mute"], width=0.62); ax.errorbar(i, v.mean() * 100, yerr=v.std() * 100, color=C["ink"], capsize=2.5, lw=1)
            ax.scatter(np.full(len(v), i) + np.linspace(-0.15, 0.15, len(v)), v * 100, s=9, color="white", ec=C["ink"], lw=0.6, zorder=3)
        ax.set_xticks(range(len(names))); ax.set_xticklabels([n[1] for n in names], rotation=40, ha="right"); ax.set_title(DIRS[d], fontsize=8.5, loc="left")
    axs[0].set_ylabel("|sensitivity − 0.95| on target test (pp)"); fig.tight_layout(); _save(fig, path)

def fig_budget(df, path, model="resnet1d"):
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9), sharey=True)
    for ax, d in zip(axs, ["A>B", "B>A"]):
        g = df[(df.direction == d) & (df.model == model) & (df.tag == "") & df.strategy.str.startswith("T4_k")].copy()
        if g.empty: continue
        g["k"] = g.strategy.str[4:].astype(int); a = g.groupby("k")[["abs_sens_gap", "abs_sens_gap_p90"]].mean() * 100
        ax.plot(a.index, a.abs_sens_gap, "o-", color=C["blue"], lw=1.6, label="T4 labelled threshold: mean"); ax.plot(a.index, a.abs_sens_gap_p90, "s--", color=C["orange"], lw=1.4, label="T4: 90th percentile of draws")
        for s, lab, ls in (("T2_frm_em", "T2 FRM-EM (no labels)", "-"), ("T0_source_threshold", "T0 source τₛ (no labels)", ":")):
            v = df[(df.direction == d) & (df.model == model) & (df.tag == "") & (df.strategy == s)].abs_sens_gap.mean() * 100
            ax.axhline(v, color=C["ink"], ls=ls, lw=1, label=lab)
        ax.set_xscale("log"); ax.set_xlabel("Labelled target ECGs available (k)"); ax.set_title(DIRS[d], fontsize=8.5, loc="left")
    axs[0].set_ylabel("|sensitivity − 0.95| (pp)"); axs[0].legend(fontsize=6.8); fig.tight_layout(); _save(fig, path)

def fig_ablation(df, path):
    rows = [("", "resnet1d", "Full (z-score, BN, 100 % data)"), ("_nonorm", "resnet1d", "− per-record z-score"), ("_frac50", "resnet1d", "50 % training data"), ("_frac25", "resnet1d", "25 % training data"),
            ("", "tinycnn", "TinyCNN"), ("", "inception", "Inception-lite"), ("", "hrv_hgb", "RR features + GBM"), ("", "hrv_lr", "RR features + LR")]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.2), sharey=True)
    for ax, d in zip(axs, ["A>B", "B>A"]):
        for i, (tag, m, lab) in enumerate(rows):
            g = df[(df.direction == d) & (df.model == m) & (df.tag == tag) & (df.strategy == "DIAG")]
            if g.empty: continue
            ax.errorbar(g.target_auroc.mean(), len(rows) - i, xerr=g.target_auroc.std() if len(g) > 1 else 0, fmt="o", color=C["blue"] if i == 0 else C["mute"], capsize=2.5, ms=5)
        ax.set_yticks(range(len(rows), 0, -1)); ax.set_yticklabels([r[2] for r in rows]); ax.set_xlabel("Target-site AUROC"); ax.set_title(DIRS[d], fontsize=8.5, loc="left")
    fig.tight_layout(); _save(fig, path)

def fig_robustness(rob, path, model="resnet1d"):
    R = rob[(rob.model == model) & (rob.tag == "") & (rob.strategy.isin(["T0_source_threshold", "T2_frm_em"]))]
    fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.0))
    for c, d in enumerate(["A>B", "B>A"]):
        g = R[R.direction == d]
        for r, (met, lab) in enumerate((("auroc", "AUROC (target)"), ("sens", "Sensitivity at operating point"))):
            ax = axs[r, c]
            for s, col, mk in (("T0_source_threshold", C["blue"], "o"), ("T2_frm_em", C["orange"], "s")):
                if met == "auroc" and s != "T0_source_threshold": continue
                gg = g[g.strategy == s]; xs, ys, es, labs = [], [], [], []
                for i, (kind, lev) in enumerate([("clean", "0")] + [("noise", str(l)) for l in (0.1, 0.25, 0.5, 1.0)] + [("wander", str(l)) for l in (0.5, 1.0)] + [("leads", k) for k in ("lead_I_only", "lead_II_only", "limb_leads_only")]):
                    q = gg[(gg.perturbation == kind) & (gg.level == lev)][met]
                    if len(q): xs.append(i); ys.append(q.mean()); es.append(q.std() if len(q) > 1 else 0); labs.append(f"{kind}\n{lev}" if kind != "clean" else "clean")
                ax.errorbar(xs, ys, yerr=es, fmt=mk + "-", color=col, lw=1.3, ms=4, capsize=2, label={"T0_source_threshold": "T0 source τₛ", "T2_frm_em": "T2 FRM-EM"}[s])
            ax.set_xticks(xs); ax.set_xticklabels([l.replace("lead_", "").replace("_only", "").replace("_leads", "").replace("limb", "limb") for l in labs], fontsize=6, rotation=60, ha="right"); ax.set_ylabel(lab)
            if met == "sens": ax.axhline(0.95, color=C["mute"], ls=":", lw=1); ax.legend(fontsize=7)
            if r == 0: ax.set_title(DIRS[d], fontsize=8.5, loc="left")
    fig.tight_layout(); _save(fig, path)

def fig_efficiency(df, path):
    D = df[(df.strategy == "DIAG") & df.direction.isin(["A>B", "B>A"]) & (df.tag == "")]
    g = D.groupby("model").agg(auroc=("target_auroc", "mean"), lat=("latency_ms", "mean"), params=("params", "mean"), macs=("macs", "mean")).reset_index()
    fig, ax = plt.subplots(figsize=(3.6, 3.0)); mk = {"resnet1d": "o", "tinycnn": "s", "inception": "^", "hrv_hgb": "D", "hrv_lr": "v"}
    for _, r in g.iterrows(): ax.scatter(r.lat, r.auroc, s=40, marker=mk.get(r.model, "o"), color=C["blue"] if r.model == "resnet1d" else C["orange"]); ax.annotate(r.model, (r.lat, r.auroc), textcoords="offset points", xytext=(4, 3), fontsize=6.5)
    ax.set_xlabel("CPU latency, batch 1 (ms)"); ax.set_ylabel("Mean target-site AUROC (both directions)"); _save(fig, path)

def fig_prevalence(sw, path):
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.8), sharey=True)
    for ax, d in zip(axs, ["A>A", "A>B"]):
        g = sw[(sw.direction == d) & (sw.model == "resnet1d") & (sw.tag == "")].groupby("prevalence")[["ppv_observed", "ppv_pred_labelshift"]].mean()
        if g.empty: continue
        ax.plot(g.index, g.ppv_observed, "o-", color=C["blue"], label="observed PPV"); ax.plot(g.index, g.ppv_pred_labelshift, "s--", color=C["orange"], label="PPV predicted by pure prior shift")
        ax.set_xscale("log"); ax.set_xlabel("Target prevalence (resampled)"); ax.set_title(DIRS[d], fontsize=8.5, loc="left")
    axs[0].set_ylabel("PPV at source threshold τₛ"); axs[0].legend(fontsize=7); fig.tight_layout(); _save(fig, path)

def fig_training(logit_dir, path, model="resnet1d"):
    import glob
    from src.evaluation.strategies import load_logits
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.6))
    for d, col in (("A>B", C["blue"]), ("B>A", C["orange"])):
        for p in sorted(glob.glob(os.path.join(logit_dir, "logits", f"{d.replace('>', '2')}_{model}_s*.npz"))):
            h = load_logits(p)["meta"]["hist"]
            axs[0].plot([e["epoch"] for e in h], [e["train_loss"] for e in h], color=col, alpha=0.7, lw=1); axs[1].plot([e["epoch"] for e in h], [e["val_auprc"] for e in h], color=col, alpha=0.7, lw=1, label=DIRS[d] if p.endswith("s11.npz") else None)
    axs[0].set_xlabel("Epoch"); axs[0].set_ylabel("Training loss"); axs[1].set_xlabel("Epoch"); axs[1].set_ylabel("Source-validation AUPRC"); axs[1].legend(); fig.tight_layout(); _save(fig, path)

def fig_confusion(df_logits_path_list, path):
    """2x2 confusion matrices at the source operating point for the seed-0 model, source-val vs target."""
    from src.evaluation.strategies import load_logits, strategy_thresholds
    from src.evaluation.metrics import confusion
    fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.8))
    for ax, p in zip(axs, df_logits_path_list):
        d = load_logits(p); th, ref = strategy_thresholds(d); t = ref["tau_s"]; tp, fp, fn, tn = confusion(d["test_y"], d["test_z"], t); M = np.array([[tn, fp], [fn, tp]], float); Mn = M / M.sum(1, keepdims=True)
        ax.imshow(Mn, cmap="Blues", vmin=0, vmax=1)
        for i in range(2):
            for j in range(2): ax.text(j, i, f"{int(M[i, j])}\n({Mn[i, j]*100:.1f}%)", ha="center", va="center", color="white" if Mn[i, j] > 0.5 else C["ink"], fontsize=8)
        ax.set_xticks([0, 1]); ax.set_xticklabels(["pred. non-AF", "pred. AF/AFL"]); ax.set_yticks([0, 1]); ax.set_yticklabels(["non-AF", "AF/AFL"]); ax.grid(False)
        ax.set_title(DIRS[d["meta"]["direction"]], fontsize=8, loc="left")
    fig.tight_layout(); _save(fig, path)
