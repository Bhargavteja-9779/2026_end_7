# Review 3 — Reviewer #3 (statistics, fairness of comparison, leakage)

## Checks I made
* Re-read `bootstrap.py::compare`: seeds are averaged within each bootstrap replicate; clusters = patients (A) or single records (B). CIs therefore ignore re-training variance (stated in Methods).
* Holm family: 8 pre-specified contrasts to T0 (4 strategies × 2 directions). Contrasts to T5, T2-BBSE/oracle and all secondary models are **exploratory** and must be labelled so.
* Leakage: `leakage_audit.json` shows 0 shared signals across partitions after de-duplication; patients spanning folds in A = 0. B has no patient IDs; near-duplicate screen coarse.

## Major concerns
1. **Same-site reference was missing from the sensitivity discussion.** A reader cannot judge a 9.3 pp B→A shortfall without the within-site shortfall. Within-site sensitivity at τ_s is 92.4 % (A→A) and 92.9 % (B→B), i.e. 2.6/2.1 pp below target.
2. **Source-threshold estimation error.** Is the shortfall merely τ_s noise? For B the source validation set has ≈948 positives (SE ≈ 0.7 pp) — negligible; for A (156 positives, SE ≈ 1.7 pp) it matters for A→B and A→A.
3. **Tests per seed vs. test-set resampling.** CI/Holm are on test-set resampling only; stated.
4. **Selective reporting risk of the fold-swap analysis.** It was run after seeing that T5 under-performed. It is reported with its limitation, not used for inference.
5. **Amendment 2 was made after peeking.** The paper must show whether it changed conclusions.
6. **Fairness of baselines:** T4 uses the original-score space and fall-back to τ_s; T5 uses the full pool; RR-GBM has no adaptation. Fine, but state that AdaBN is unavailable for non-BN models.

## Recommendation
Major revision.

## Author response / changes made
* (1),(2) Added same-site sensitivity with CIs and the binomial standard error of the B-derived threshold to Results.
* (4) Fold-swap labelled "not pre-specified" in Methods, Results, Limitations and Supplementary S7.
* (5) **New analysis** `experiments/run_amendment2_comparison.py` → Supplementary Table S10: with the original pool (folds 1–8) the B→A T5 gap was 6.5 pp, with the amended pool 6.2 pp; T1/T2/T3 changed by ≤0.3 pp. The Methods now says the amendment changed no conclusion and that its label-quality rationale does **not** explain the residual gap. (My initial interpretation of the T5 shortfall as label noise was not supported by this check.)
* (6) Exploratory status of non-family contrasts is stated in Supplementary S9's caption (Holm only for the 8).
