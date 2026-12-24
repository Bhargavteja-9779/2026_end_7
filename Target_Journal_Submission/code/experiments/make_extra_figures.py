"""Figure 8 (transport summary: sensitivity at the source-selected threshold across all target test sets; per-fold B->A)."""
import json, os, sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, pandas as pd
mode = sys.argv[sys.argv.index("--mode") + 1] if "--mode" in sys.argv else "full"; out = os.path.join("results", mode)
S = json.load(open(os.path.join(out, "statistics.json"))); R = json.load(open(os.path.join(out, "risk_analyses.json"))); G = json.load(open(os.path.join(out, "third_site", "statistics_georgia.json")))
GR = pd.read_csv(os.path.join(out, "third_site", "raw_results_georgia.csv")); pf = pd.read_csv(os.path.join(out, "tables", "table_perfold_B2A.csv")); JB = R["joint_threshold_bootstrap"]; E = R["extended_B2A"]["all_folds_1-8_and_10"]["T0"]["sens"]
rows = [("A→B (B test)", S["t0_ci"]["A>B"]["sens"]["mean"], S["t0_ci"]["A>B"]["sens"]["ci95"], JB["A>B"]["sens_ci95"]),
        ("B→A (fold 10, pre-specified)", S["t0_ci"]["B>A"]["sens"]["mean"], S["t0_ci"]["B>A"]["sens"]["ci95"], JB["B>A"]["sens_ci95"]),
        ("B→A (all 18,930 unseen ECGs, post hoc)", E["point"], E["ci95"], JB["B>A_extended_T0"]["sens_ci95"]),
        ("A→G (Georgia)", GR[(GR.strategy=="T0_source_threshold")&(GR.direction=="A>G")].sens.mean(), G["t0_ci"]["A>G"]["sens"]["ci95"], G["joint_bootstrap"]["A>G"]["sens_ci95"]), ("B→G (Georgia)", GR[(GR.strategy=="T0_source_threshold")&(GR.direction=="B>G")].sens.mean(), G["t0_ci"]["B>G"]["sens"]["ci95"], G["joint_bootstrap"]["B>G"]["sens_ci95"])]
fig, ax = plt.subplots(1, 2, figsize=(11, 4), gridspec_kw={"width_ratios": [1.25, 1]})
for i, (nm, m, c, j) in enumerate(rows):
    y = len(rows) - i
    if j: ax[0].plot([100 * j[0], 100 * j[1]], [y + .17] * 2, color="#bbbbbb", lw=5, solid_capstyle="butt", label="including threshold selection" if i == 0 else None)
    ax[0].plot([100 * c[0], 100 * c[1]], [y] * 2, color="#1f4e79", lw=2.2, label="test-set sampling only" if i == 0 else None); ax[0].plot(100 * m, y, "o", color="#1f4e79")
ax[0].axvline(95, ls=":", color="k"); ax[0].set_yticks(range(len(rows), 0, -1)); ax[0].set_yticklabels([r[0] for r in rows], fontsize=8.5); ax[0].set_xlabel("Sensitivity at source-selected threshold (%)"); ax[0].legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.45, -0.17), ncol=2, frameon=False); ax[0].set_xlim(70, 100)
ax[0].set_title("Sensitivity across target test sets (95 % CI)", fontsize=10)
for strat, col, nm in (("T0", "#1f4e79", "source threshold"), ("T1", "#c55a11", "AdaBN")):
    g = pf[pf.strategy == strat]; ax[1].plot(g.fold.astype(str), 100 * g.sens, "o-", color=col, label=nm)
ax[1].axhline(95, ls=":", color="k"); ax[1].set_xlabel("PTB-XL stratified fold"); ax[1].set_ylabel("Sensitivity (%), B-trained model"); ax[1].legend(fontsize=8); ax[1].set_title("B→A by PTB-XL fold (fold 10 = pre-specified test)", fontsize=10); ax[1].set_ylim(85, 99)
for a_ in ax: a_.spines[["top", "right"]].set_visible(False)
plt.tight_layout(); plt.savefig(os.path.join(out, "figures", "fig_transport_summary.png"), dpi=200); print("saved")
