# Review 11 — residual-risk reduction round (requested by the user: "remove all remaining rejection risks")

Method: each residual risk from `final_audit.md` was classified as (a) reducible by real work, or (b) not reducible without fabrication / human action. Only (a) was acted on. Nothing below was tuned after seeing results; Amendment 3 was written into `code/experiments/protocol.md` before the Georgia files were opened.

## Reducible risks — actions and what they showed
| Risk | Action | Outcome (files) |
|---|---|---|
| Only two datasets → "generalisation" unsupported | Downloaded Georgia (Emory; PhysioNet/CinC 2020, CC BY 4.0), applied the existing models with no retraining (`run_third_site.py`) | Threshold failed more clearly: sensitivity 85.0 % (A→G) and 76.1 % (B→G); AUROC 0.93; PPV over-predicted by 32/25 pp (`results/third_site/`). This **strengthens** the central claim and shows A→B was the most favourable target set |
| B→A rests on 157 positives; fold-dependent | Post hoc extended test on all 18,930 PTB-XL ECGs unseen by B-trained models (1,414 positives), by fold and human-validated subset | **Changes the B→A estimate**: 91.6 % (CI 90.2–93.0), shortfall 3.4 pp, not 9.3 pp; fold 10 is the worst of nine folds. Manuscript abstract, results, discussion, Table 5 and conclusions rewritten accordingly (H1 not supported on the larger test) |
| CIs ignore threshold-selection variance | Joint bootstrap of validation resampling (τ_s re-selected) and test sampling | A→B interval widens from 95.5–97.2 to 89.5–98.6 %; B→A (fold 10) unchanged; extended B→A 89.8–93.4 % (`risk_analyses.json`) |
| AdaBN + labels combination not tested | T6(k) | No benefit over T4(k) (e.g. k = 250 B→A gap 7.3 vs 7.1 pp) (`table_T6_adabn_labelled.csv`) |
| Clinical meaning of pp changes unclear | Per-1,000-ECG consequence table at 3 % hypothetical and observed prevalence | `table_clinical_per1000.csv`, Supplementary S15 (illustrative only) |
| Reproducibility claim ("CPU runs repeatable") untested | Retrained one model per direction from scratch | **Claim was false**: scores are not bit-identical; AUROC agrees to ≤ 0.0004, single-model T0 sensitivity differs by up to 1.3 pp and B→A AdaBN by 3.8 pp. README and limitations corrected; justifies 5 seeds |
| Accidental overwrite of archived logits | Contaminated archive pruned to the intact files, README added, migration script guarded by `ALLOW_REFRESH=1` | disclosed in `final_audit.md` |
| Abstract too long | Methods-and-results paragraph compressed (≈190 words); total still ≈340 words, journal limit unverified | partly |

## Follow-up additions (same round)
* Georgia cross-site duplicate audit against PTB-XL and Chapman/Ningbo: 0 exact and 0 near duplicates (max cosine 0.92/0.94) (`results/third_site/georgia_crosssite_duplicate_audit.json`).
* Georgia joint bootstrap including source-threshold selection: A→G 71.0–90.6 % (SD 5.6 pp), B→G 71.6–80.4 %; Holm adjustment over the ten Georgia contrasts (all adjusted P ≤ 0.023).
* Georgia evaluated for TinyCNN and Inception-lite too (T0 sensitivity 77–84 %), same picture (Supplementary S18).
* Topic-based TRIPOD+AI-style checklist added (`supplementary/TRIPOD_AI_checklist.md`); item numbers intentionally not reproduced, authors must transfer it to the official form.

## Not reducible without fabrication or human action (left as risks)
Modest methodological novelty; unverified Europace guidelines/APC/quartile (site blocked); 72-day cap (measured median 76 d); human declarations and AI-use disclosure; absence of prospective/clinical-outcome data; B has no patient IDs and Georgia has no patient IDs either; labels unharmonised across sites; prior-art search at abstract level only.

## New limitations added to the manuscript
Georgia analysis exploratory and unadjusted; Georgia labels from header annotations, 91 duplicates; post hoc status of extended test and joint bootstrap; non-bit-reproducible training.

## Net effect on conclusions
The qualitative message (discrimination transfers, operating point does not, prevalence does not explain precision loss, label-free repair does not help, local labels needed) is unchanged; the **magnitude for B→A was over-stated by the pre-specified fold** and is now reported as 3.4 pp (extended) alongside 9.3 pp (pre-specified); the third site shows larger failures (10–19 pp).
