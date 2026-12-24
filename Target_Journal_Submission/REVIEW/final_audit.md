# Final audit (consistency, claim–evidence, citations, reproducibility) and rejection-risk report

Date of audit: 2026-12-23 (updated after the residual-risk round, `review_11_residual_risk.md`; the table below was revised accordingly). Manuscript: `manuscript/Final_Manuscript.docx` (+ `.pdf`, 19 pages), `supplementary/Supplementary_Material.docx`, `manuscript/cover_letter.docx`.

## 1. Final consistency audit
| Check | Method | Result |
|---|---|---|
| Every result number machine-generated | all values in the manuscript are f-string expressions over `raw_results.csv`, `statistics.json`, `metrics.json`, `leakage_audit.json`, `table_*.csv` (`scripts/manuscript_numbers.py`, `build_manuscript.py`); hard-coded qualitative statements verified by script (AUROC drop under noise ≤0.013; EM/BBSE over-estimate A→B prevalence by 6.5/6.2 pp, HDy 3.1 pp; observed PPV < predicted at all five prevalences; small CNNs within 0.01 AUROC) | pass |
| Abstract ↔ Results ↔ Discussion ↔ Conclusion | read end-to-end after the last rebuild | consistent; abstract carries the fold-swap caveat and 157-positive caveat |
| Tables ↔ figures ↔ text | figure captions checked against plotting code; one defect found and fixed (Figure 3 caption claimed bootstrap intervals, plot shows SD over seeds) | pass after fix |
| Code ↔ paper | hyper-parameters, T1/T3 definitions, k* definition compared to code (Review 4); undocumented hyper-parameters added; k* mean-vs-median discrepancy disclosed | pass after fix |
| Splits/leakage | `results/leakage_audit.json`: 0 shared signals between partitions after de-duplication; 0 PTB-XL patients across folds; B has no patient IDs (disclosed) | pass with disclosed limitation |
| Pre-specification claim | git history: protocol first committed 06:12, training began 05:23 → manuscript no longer says "committed before training"; says ordering rests on authors' record | corrected |
| Amendment 2 | analysed (Supp. Table S10): T5 B→A gap 6.5 pp (original pool) vs 6.2 pp (amended); conclusions unchanged | disclosed |
| Accidental re-run of one-off migration script (`refresh_adapt.py`) | overwrote 17 archived preliminary logits; those were deleted from the archive; main ResNet-1D archive intact; script now guarded by `ALLOW_REFRESH=1`; derived tables regenerated and unchanged | disclosed here |
| Inflated language | scan for revolutionary/unprecedented/guaranteed/100 %/solves/state-of-the-art/outperform | none used as claims |

## 2. Claim–evidence audit (principal claims)
| # | Claim | Evidence (file) | Status |
|---|---|---|---|
| C1 | Target AUROC 0.983 (A→B), 0.967 (B→A) | `raw_results.csv` DIAG rows, `table_discrimination` | supported |
| C2 | Sens at τ_s 96.4 % (CI 95.5–97.2) A→B; 85.7 % (80.4–90.8) B→A | `statistics.json: t0_ci` | supported; B→A imprecise |
| C3 | B→A shortfall depends on PTB-XL fold (3.8 pp when folds 9/10 swapped; 3.4 pp on all 18,930 unseen PTB-XL ECGs; fold 10 worst of 9 folds) | `fold_swap.csv`, `risk_analyses.json`, `table_perfold_B2A.csv` (post hoc) | supported, labelled post hoc |
| C13 | On Georgia the source threshold gave 85.0 % (A→G) and 76.1 % (B→G) sensitivity | `results/third_site/raw_results_georgia.csv`, `statistics_georgia.json` | supported; exploratory, no multiplicity adjustment |
| C14 | Including threshold-selection variance widens A→B sensitivity CI to 89.5–98.6 % | `risk_analyses.json` | supported |
| C16 | Georgia: no duplicates vs PTB-XL/Chapman; model families agree (T0 sens 77–85 %) | `georgia_crosssite_duplicate_audit.json`, S18 | supported |
| C15 | Re-training with identical seed is not bit-reproducible (AUROC ≤ 0.0004, operating point up to 3.8 pp) | `table_determinism.csv` | supported (one model per direction) |
| C4 | Prior-shift model over-predicts PPV (16.4 pp A→B; 7.1 pp B→A; 1.0 pp B→B) | `statistics.json: t0_ci` | supported A→B; B→A interval 2.7–11.4 |
| C5 | FRM does not improve the gap (A→B +0.4 pp, B→A +0.3 pp ns; HDy B→A +1.8 pp worse) | `statistics.json` contrasts, Holm | supported (H3 not supported) |
| C6 | AdaBN reduces B→A gap by 2.9 pp (1.1–4.9, Holm P 0.004), not A→B; architecture-dependent | contrasts, `table_variants` | supported for ResNet-1D only |
| C7 | k* = 500 (A→B), 250 (B→A) | `metrics.json` | supported (mean-based) |
| C8 | At matched specificity ResNet-1D ≫ RR-GBM | `table_sens_at_fixed_spec.csv` | supported |
| C9 | Lead-reduction collapse is expected for a 12-lead network | `robustness.csv` | stated as degraded-input test |
| C10 | "No study found that…" | OpenAlex/PubMed/arXiv/Crossref searches (abstract level only) | qualified in text |
| C11 | Europace JIF 10.2, rank 17/237, Q1 | search snippets only (OUP blocked) | **unverified; derived quartile** |
| C12 | Europace median 76 d received→accepted | PubMed history dates, n=185, measured by me | measured, not journal-published; **exceeds the 72-day cap** |

## 3. Citation audit
23 references. Each was resolved by DOI (Crossref) or arXiv id and the returned title checked (`supplementary/references_verified.json`, `_pass2.json`, `_pass3.json`). Dropped as unverifiable: Holm 1979, Efron 1979 (Crossref returned wrong records), and several spurious title matches. arXiv:2612.31938 (Xu 2026) is cited only for its abstract-level statement; full texts of prior-art papers were not read. Reference style is a generic numbered Vancouver style, not verified against Europace's current requirements.

## 4. Reproducibility audit
* `python run_all.py --mode quick` was executed from a clean `results/quick` (re-run after the Amendment-3 code changes; 12 unit tests): leakage audit, 11 unit tests (passed), 26 training jobs, robustness, report (twice), extra analyses — **completed without error**. (Quick-mode numbers are smoke-test values, not results.)
* Full results: 82 trained/derived result sets (`results/logits/`), regenerated tables identical across two report passes. **Retraining is not bit-reproducible** (tested; Supplementary S16): conclusions rest on 5 seeds and the released per-ECG scores, not on re-running a single seed.
* Not re-run from scratch end-to-end in full mode after the final code change (≈6–7 h); individual stages were re-run in full mode.
* Data download and caching require ≈6 GB and PhysioNet access.

## 5. Rejection-risk report
| # | Category | RISK | EVIDENCE | SEVERITY | MITIGATION | FIXED? |
|---|---|---|---|---|---|---|
| 1 | Novelty | Reviewer calls it incremental (all components known; FRM is a composition) | `supplementary/novelty_map.md` | High | Framed as audited empirical protocol; FRM called a baseline; negative results reported | Partly (cannot add novelty honestly) |
| 2 | Scientific rigor | Small pre-specified B→A test (157 positives), fold-dependent magnitude | 9.3 pp (fold 10) vs 3.8 (swap) vs 3.4 (18,930 ECGs, post hoc) | Medium (was High) | Larger post hoc test added; all numbers shown; headline B→A shortfall restated; joint bootstrap added | Substantially reduced |
| 3 | Dataset validity | B enriched, label-ordered, duplicates, no patient IDs, 82 % flutter; labels not harmonised | `leakage_audit.json` | High | Dedup, audit, AF-only and no-precordial analyses | Partly |
| 4 | Leakage | B has no patient IDs; near-duplicate screen coarse | audit | Medium | Stated; exact duplicates removed; 0 shared signals | Partly |
| 5 | Statistical | CIs ignore re-training; non-family and Georgia contrasts exploratory | Methods | Medium | Joint bootstrap now includes source-threshold variance; Holm for pre-specified family; Georgia unadjusted and labelled exploratory | Partly |
| 6 | Baseline fairness | AdaBN only TTA; labels used only for thresholds; RR baseline compared at matched specificity | Review 8 | Medium | Added matched-spec table; limitations | Partly |
| 7 | Reproducibility | Full run takes 6–7 h; B download; **retraining not bit-reproducible** | `table_determinism.csv` | Low–Medium | Quick mode, resumable jobs, fixed seeds, released scores, 5 seeds, disclosed | Disclosed |
| 8 | Generalisation | Prospective data absent; three retrospective sites only | Georgia third site, 10–19 pp shortfall | Medium (was High) | Third site added (exploratory, no retraining); prospective data cannot be added | Partly |
| 9 | Journal scope | Methods-heavy study may be judged out of scope for a clinical EP journal | Review 9 | High | Clinical framing, cover letter candour | Uncertain |
| 10 | Journal requirements | Europace General Instructions page was later read (partly verbatim): abstract headings, 5,000-word limit, What's New?, Vancouver six-author references, double spacing, alt text now implemented; **APC, abstract word limit, AI-disclosure rules and EHRA AI checklist still unverified** | `journal_selection/journal_verification.md` | Low–Medium (was Medium) | Manuscript reformatted (main text 4,911 words); remaining items flagged for authors | Mostly |
| 11 | Timeline | User cap 72 d; Europace measured median 76 d (IQR 54–96; 45 % ≤72 d); journal-published times unknown; no guarantee possible | `evidence/pubmed_acceptance_times.json` | High vs user's constraint | Stated plainly; no alternative journal met fit+Q1+≤72 d | **No** |
| 12 | Ethics / AI-use / authorship | Declarations (authors, COI, funding, AI-assistance disclosure) are placeholders; authorship/accountability is for humans | manuscript Declarations | High | Flagged; human completion required | **No** |
| 13 | Writing / format | Abstract ≈365 words (limit not found on the page read); equations as OMML (render checked in LibreOffice); journal abbreviations in references unverified; no graphical abstract produced (Figure 8 designated representative figure) | Review 7 | Low | Journal format applied | Partly |

## 6. Final decision
**READY FOR SUBMISSION — CONDITIONAL, with no further experiments required.** (Re-assessed after the residual-risk round: the added experiments changed the B→A numbers and strengthened the generalisation evidence; no experiment is known to be outstanding, but a reviewer may reasonably ask for prospective or additional external cohorts, which cannot be supplied here.)
The scientific work is complete, audited and consistently reported, including negative results. It is **not** unconditionally ready, because the following are outside what could be done autonomously, none of which is an experiment: (i) live Europace author guidelines, APC, limits and quartile must be verified by the authors (site blocked automated access); (ii) all human declarations (authors, funding, COI, CRediT, ethics, AI-use disclosure) must be completed and accepted by human authors who take responsibility for the content; (iii) the user's hard limit of 72 days from submission to acceptance **cannot be promised**: the measured Europace median (76 d) is above it and acceptance time depends on revisions. If the 72-day cap is binding, Europace does not satisfy it for the typical paper, and no better-fitting Q1 alternative was found in the comparison (`journal_selection/journal_comparison.md`).
