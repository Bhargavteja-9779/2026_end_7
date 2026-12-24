"""Builds the Supplementary Material DOCX and the cover letter DOCX from result files."""
import argparse, json, os, sys
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.docx_helpers import *
from scripts.manuscript_numbers import load, DIRN

ap = argparse.ArgumentParser(); ap.add_argument("--res", default="results/full"); ap.add_argument("--manuscript", default="../manuscript"); ap.add_argument("--supp", default="../supplementary"); a = ap.parse_args()
N = load(a.res); FIG = os.path.join(a.res, "figures"); TAB = os.path.join(a.res, "tables"); os.makedirs(a.supp, exist_ok=True)
rd = lambda n: pd.read_csv(os.path.join(TAB, n + ".csv"))

d = new_document(size=11, line_spacing=1.2, line_numbers=False)
para(d, "Supplementary Material", bold=True, align="center", size=15)
para(d, "Transport of a 95 %-sensitivity AF/flutter ECG operating point between two public 12-lead datasets", italic=True, align="center")
heading(d, "S1. Protocol and amendments", 1)
for line in open("experiments/protocol.md").read().split("\n"):
    if line.startswith("## "): heading(d, line[3:], 2)
    elif line.startswith("# "): continue
    elif line.strip(): para(d, line.replace("**", "").lstrip("*| ").strip(), size=9.5, spacing=1.1)
heading(d, "S2. Data audit", 1)
L = N.leak; nr = N.near
para(d, f"Exact duplicate signals: within A {L['exact_duplicate_signals']['within_A']}, within B {L['exact_duplicate_signals']['within_B']}, across sites {L['exact_duplicate_signals']['across_sites']}. After keeping the first occurrence of each duplicated B signal, shared signals between partitions: " + ", ".join(f"{k} {v}" for k, v in L['B_exact_duplicate_signals_shared_between_partitions_AFTER_dedup'].items()) + f". PTB-XL patients spanning more than one fold: {L['A_patients_spanning_multiple_folds']} of {L['A_patients']}. B patient identifiers available: {L['B_patient_ids_available']} ({L['B_note']})")
para(d, "Near-duplicate screen (cosine similarity ≥ 0.995 after decimation to 25 Hz of leads I, II, V1 and a random projection; coarse, not a proof of absence): " + json.dumps(nr)[:600])
_g = os.path.join(a.res, "third_site", "georgia_crosssite_duplicate_audit.json")
if os.path.exists(_g): para(d, "Georgia cross-site duplicate audit (exact signal hash and cosine similarity of a coarse lead-II signature, threshold 0.995): " + json.dumps(json.load(open(_g))))
para(d, "Preprocessing leakage: " + str(L.get("preprocessing_leakage", ""))[:700])
heading(d, "S3. Supplementary tables", 1)
para(d, "Table numbering: S1 subgroups; S2 ablations and model variants; S3 label-budget thresholds; S4 other sensitivity targets; S5 robustness; S6 computational cost; S7 fold-swap analysis; S8 McNemar contrasts; S9 all bootstrap contrasts; S12–S17 revision-round analyses (Amendment 3: extended B→A test, joint bootstrap, T6, clinical consequences, determinism, Georgia); S10 Amendment-2 comparison; S11 sensitivity at fixed specificity.", size=10)
table_from_df(d, rd("table_subgroups").round(3), "S1", "Subgroup results at selected strategies (mean over seeds). sens_sd = SD of sensitivity over seeds.", font=6)
table_from_df(d, rd("table_variants"), "S2", "Variants: normalisation, training-set size, AF-only label, model families (target-site AUROC, source-threshold behaviour and FRM gaps).", font=6)
table_from_df(d, rd("table_label_budget"), "S3", "Threshold chosen on k labelled target ECGs (200 draws per seed, 5 seeds; mean ± SD over seeds).", font=7)
table_from_df(d, rd("table_sensitivity_targets"), "S4", "Strategies at source-sensitivity targets 0.90 and 0.98 (ResNet-1D; sens, SD over seeds; gap = |sens − target|, flag rate, PPV).", font=6.5)
table_from_df(d, rd("table_robustness").round(3), "S5", "Robustness to noise (σ relative to per-lead SD), baseline wander and lead reduction (other leads zero-filled; 12-lead network). Averages over seeds.", font=6)
table_from_df(d, rd("table_efficiency"), "S6", "Model size and CPU cost (4 CPU cores, no GPU; batch 1). Full pipeline: about 6–7 h on this hardware; quick mode: minutes.", font=8)
sw = pd.read_csv(os.path.join(a.res, "fold_swap.csv")).groupby("strategy").agg(sens=("sens", "mean"), sens_sd=("sens", "std"), spec=("spec", "mean"), abs_sens_gap=("abs_sens_gap", "mean")).round(4).reset_index()
table_from_df(d, sw, "S7", "Not pre-specified: B→A with the roles of PTB-XL folds 9 and 10 swapped (fold 10 = adaptation pool; fold 9 = test); same trained models, 5 seeds.", font=8)
st = N.stats["tests"]
mc = pd.DataFrame([{"direction": dn, "contrast": k, "positives a_only/b_only (P)": f"{v['positives']['a_only']}/{v['positives']['b_only']} ({v['positives']['p']:.3g})", "negatives a_only/b_only (P)": f"{v['negatives']['a_only']}/{v['negatives']['b_only']} ({v['negatives']['p']:.3g})"} for dn in st for key, blk in st[dn].items() if key.startswith("mcnemar") for k, v in blk.items()])
table_from_df(d, rd("table_sens_at_fixed_spec").rename(columns={"dr": "direction"}), "S11", "Sensitivity at fixed specificity (95 % and 99 %) on the target test partition, threshold taken from the target negatives (diagnostic only; not an operating-point strategy). Mean, SD over seeds.", font=8)
table_from_df(d, mc, "S8", "McNemar tests on paired alert decisions (seed 11 only; exact binomial; not corrected for multiplicity and not independent of the main contrasts).", font=7)
ct = pd.DataFrame([{"direction": dn, "contrast": k, "metric": m, "mean Δ (pp)": round(100 * v[m]["mean_delta"], 2), "95 % CI": f"{100*v[m]['ci95'][0]:.2f} to {100*v[m]['ci95'][1]:.2f}", "raw P": round(v[m]["p"], 4)} for dn in st for k, v in st[dn].items() if not k.startswith("mcnemar") for m in ("abs_sens_gap", "sens", "spec")])
table_from_df(d, ct, "S9", "All paired cluster-bootstrap contrasts (2,000 replicates; seeds averaged within replicate). Only the eight contrasts to T0 (T1, T2-EM, T2-HDy, T3-EM × two directions) form the pre-specified Holm family (adjusted P in statistics.json); all other rows are exploratory and unadjusted.", font=6)
table_from_df(d, rd("table_amendment2_comparison"), "S10", "B→A strategies with the original adaptation pool (PTB-XL folds 1–8; preliminary logits) and the amended pool (fold 9), ResNet-1D, 5 seeds; gap = |sensitivity − 0.95|.", font=8)
RA = json.load(open(os.path.join(a.res, "risk_analyses.json"))); GS = json.load(open(os.path.join(a.res, "third_site", "statistics_georgia.json"))); GR = pd.read_csv(os.path.join(a.res, "third_site", "raw_results_georgia.csv"))
ext = pd.DataFrame([{"subset": k, "n": v["n"], "positives": v["n_pos"], **{f"{st} {m}": f"{100*v[st][m]['point']:.1f} ({100*v[st][m]['ci95'][0]:.1f}–{100*v[st][m]['ci95'][1]:.1f})" for st in ("T0", "T1_adabn") for m in ("sens", "spec")}} for k, v in RA["extended_B2A"].items()])
table_from_df(d, ext, "S12a", "Post hoc extended B→A test (B-trained ResNet-1D, 5 seeds, patient-level cluster bootstrap; % with 95 % CI). Fold 10 only reproduces the pre-specified test.", font=7)
table_from_df(d, rd("table_perfold_B2A").round(4), "S12b", "B→A sensitivity at τ_s (T0) and with AdaBN (T1) by PTB-XL fold (mean over 5 seeds); fold 9 is the adaptation pool and is excluded; validated_share = fraction of the fold's ECGs flagged as human-validated.", font=7.5)
jb = pd.DataFrame([{"analysis": k, "sensitivity 95 % interval incl. threshold selection (%)": f"{100*v['sens_ci95'][0]:.1f}–{100*v['sens_ci95'][1]:.1f}", "SD (pp)": round(100*v["sens_sd"], 2)} for k, v in RA["joint_threshold_bootstrap"].items()])
table_from_df(d, jb, "S13", "Joint bootstrap of source-validation threshold selection and target test sampling (1,000 replicates; seeds averaged within replicate; networks not re-trained). The validation split of A is resampled by patient, that of B by record.", font=8)
table_from_df(d, rd("table_T6_adabn_labelled").round(3), "S14", "T6(k): AdaBN-scored model with a threshold from k labelled target ECGs (mean over 200 draws × 5 seeds) compared with T4(k) (original scores); abs_gap = |sensitivity − 0.95| as a fraction.", font=8)
table_from_df(d, rd("table_clinical_per1000"), "S15", "Illustrative consequences per 1,000 ECGs screened at a hypothetical 3 % prevalence and at the target set's observed prevalence (means of sensitivity and specificity of the ResNet-1D over seeds; not a clinical-utility analysis).", font=8)
table_from_df(d, rd("table_determinism"), "S16", "Reproducibility check: one ResNet-1D per direction (seed 11) retrained from scratch and compared with the released model. Scores are not bit-identical (CPU threading); AUROC agrees to ≤ 0.0004 whereas single-model operating-point sensitivity differs by up to 3.8 pp.", font=8)
g17 = GR[GR.strategy != "DIAG"].groupby(["direction", "strategy"])[["sens", "spec", "abs_sens_gap", "flag_rate", "ppv"]].agg(["mean", "std"]).round(4); g17.columns = [f"{a_}_{b_}" for a_, b_ in g17.columns]
table_from_df(d, g17.reset_index(), "S17", f"Georgia (third site): all strategies for the A-trained (A>G) and B-trained (B>G) ResNet-1D; mean and SD over 5 seeds. Test set {GS['n_test']:,} ECGs ({GS['n_pos_test']} positives); adaptation pool {GS['n_adapt']:,} ECGs; {GS['n_duplicates_removed']} exact duplicates removed; positives overall: AF {GS['n_af']}, flutter {GS['n_flutter']}.", font=6)
_rows = []
for m_, nm in (("", "resnet1d"), ("_tinycnn", "tinycnn"), ("_inception", "inception")):
    g_ = pd.read_csv(os.path.join(a.res, "third_site", f"raw_results_georgia{m_}.csv")); g_ = g_[g_.strategy.isin(["T0_source_threshold", "T1_adabn", "T2_frm_em", "T3_adabn_frm_em", "T5_oracle_labels"])]
    dg = pd.read_csv(os.path.join(a.res, "third_site", f"raw_results_georgia{m_}.csv")); dg = dg[dg.strategy == "DIAG"].groupby("direction").target_auroc.mean()
    for (dn, st_), r_ in g_.groupby(["direction", "strategy"]): _rows.append({"model": nm, "direction": dn, "strategy": st_, "AUROC": round(dg[dn], 3), "sens (%)": round(100*r_.sens.mean(), 1), "spec (%)": round(100*r_.spec.mean(), 1), "seeds": len(r_)})
table_from_df(d, pd.DataFrame(_rows), "S18", "Georgia (third site): model families (ResNet-1D 5 seeds, TinyCNN and Inception-lite 3 seeds; mean over seeds).", font=7)
heading(d, "S4. Supplementary figures", 1)
for fn, lab, cap in [("fig_roc_pr.png", "S1", "ROC and precision–recall curves of the ResNet-1D on each target."), ("fig_variants.png", "S2", "Variants and model families."), ("fig_efficiency.png", "S3", "Accuracy against CPU latency."),
                     ("fig_training.png", "S4", "Training curves (source-validation AUPRC)."), ("fig_confusion.png", "S5", "Confusion matrices at the source threshold.")]:
    if os.path.exists(os.path.join(FIG, fn)): figure(d, os.path.join(FIG, fn), 15, lab, cap, cap)
heading(d, "S5b. Full list of limitations (S19)", 1)
para(d, "S19. " + open(os.path.join(a.supp, "limitations_full.txt")).read(), size=10)
heading(d, "S5. Literature search and reference verification", 1)
para(d, "Searches used OpenAlex, PubMed, arXiv and Crossref (2019–2026); Google Scholar, IEEE Xplore and ACM DL could not be queried from the analysis environment, patents were not searched, and the search was not a systematic review. Only abstracts/metadata were read; full texts of prior-art papers were not. The literature matrix and the novelty map are in the code package (supplementary/literature_matrix.md, novelty_map.md). Every reference in the manuscript was resolved by DOI (Crossref) or arXiv identifier and its title checked; the machine-readable records are in supplementary/references_verified*.json.")
para(d, "A literature matrix (abstract-level) follows.", size=10)
for line in open(os.path.join(a.supp, "literature_matrix.md")).read().split("\n")[:40]:
    if line.startswith("|") and "---" not in line: para(d, line.strip("| ").replace(" | ", " — "), size=7.5, spacing=1.0)
heading(d, "S6. Reproduction", 1)
para(d, "pip install -r requirements.txt; python scripts/download_data.py; python scripts/leakage_audit.py; python run_all.py --mode quick (minutes) or --mode full (about 6 h on 4 CPU cores); python scripts/build_manuscript.py. Seeds and splits are fixed in config/default.yaml and src/data/datasets.py.", size=10)
d.save(os.path.join(a.supp, "Supplementary_Material.docx"))

# ------------------------------------------------------------ cover letter
c = new_document(size=11, line_spacing=1.15, line_numbers=False)
para(c, "[Date]"); para(c, "To the Editor-in-Chief, EP Europace (Oxford University Press / European Society of Cardiology)"); para(c, "[Journal's current submission system and editor name to be confirmed by the authors]", italic=True, size=9)
para(c, "**Re: Original research submission — Does a 95 %-sensitivity atrial fibrillation screening threshold survive a change of ECG cohort?**")
for t in [
 "Dear Editor,",
 f"We submit for consideration an original research article on a question that matters for the clinical deployment of AI-enabled ECG tools for atrial fibrillation and flutter: when a screening threshold is fixed to give 95 % sensitivity in one cohort, does it keep that sensitivity and an acceptable alert burden in another cohort? Using three public 12-lead ECG datasets (PTB-XL, Chapman-Shaoxing/Ningbo and, as an exploratory third site, Georgia) with a pre-specified protocol, we find that discrimination transferred (AUROC {N.dnum('A>B','target_auroc')} and {N.dnum('B>A','target_auroc')}) but the operating point did not follow reliably: sensitivity at the source threshold was {N.pct('A>B','T0_source_threshold','sens')} % A→B and {N.pct('B>A','T0_source_threshold','sens')} % B→A on the pre-specified test fold (a larger post hoc B→A test gave {100*RA['extended_B2A']['all_folds_1-8_and_10']['T0']['sens']['point']:.1f} %), and {100*GS['t0_ci']['A>G']['sens']['mean']:.0f} % and {100*GS['t0_ci']['B>G']['sens']['mean']:.0f} % on the Georgia cohort, and a pure prevalence-shift model over-predicted positive predictive value by {N.dg('A>B','ppv_labelshift_err')[0]*100:.1f} percentage points in one direction. Label-free prevalence-based re-thresholding did not help, adaptive batch normalisation helped in one direction, and locally labelled thresholds needed a few hundred labelled ECGs to be preferable.",
 "We believe the work fits Europace because it concerns rhythm-management tools and the evidence needed to deploy them across populations, and because the journal has published AI-ECG studies with external testing. We are explicit about its limits: it is retrospective, uses public datasets with imperfect and unharmonised labels, one dataset lacks patient identifiers, the pre-specified B→A test rests on 157 positives (a larger test was added post hoc), the Georgia analysis is exploratory, and the methodological novelty is modest — the contribution is an audited, pre-specified empirical protocol and its findings, not a new algorithm. We report negative results (the label-free repair hypothesis was not supported), two protocol amendments (one made after a first look at results) and an unplanned supplementary analysis, all labelled as such.",
 "The manuscript has not been published or submitted elsewhere. All data are public; all code, split definitions, per-ECG scores and result tables are provided. [Authors: confirm funding, competing interests, author contributions, ethics statement and the disclosure of AI assistance in drafting and analysis required by the journal's policy before submission.]",
 "[Suggested reviewers: the journal's instructions page, as read when preparing this draft, asks for three suggested referees and ORCID iDs for authors; these must be supplied by the authors, none are proposed here. The same page reportedly asks that any use of AI be disclosed (possibly in the cover letter) and, for AI-based studies, an EHRA AI checklist; the authors must verify and complete this, and the AI-assistance statement in the manuscript Declarations.]",
 "Yours sincerely,", "[Corresponding author name, affiliation and contact — to be completed by the authors]"]:
    para(c, t, align="justify")
c.save(os.path.join(a.manuscript, "cover_letter.docx")); print("supplement + cover letter saved")
