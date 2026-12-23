# Review 5 — Reviewer #5 (dataset validity and generalisation)

## Checks I made
* `leakage_audit.json`: B record-ID deciles have AF/AFL prevalence 0.23, 0.24, 0.36, 1.00, 0.35, 0, 0, 0, 0, 0 → B is an assembled, label-ordered collection; random splitting inside B therefore makes the B test partition i.i.d. with B train but says nothing about B's real clinical population.
* 970 B records (≈2 %) have flat precordial leads; 127 are in the B test partition; the model flags 75.8 % of them (spec 24 %) although they are mostly negative.
* PTB-XL: `validated_by_human` 100 % in folds 9–10, 64–68 % in folds 1–8; positives are defined from SCP rhythm statements, not from an adjudicated reference; records without a rhythm statement (769) were dropped.

## Major concerns
1. **Amendment 1 promised a sensitivity analysis excluding B records without precordial leads.** Only a test-side subgroup was initially done; the training-side exclusion was missing. *(Verified omission.)*
2. **Label harmonisation:** two different label sources (PTB-XL SCP statements; Chapman SNOMED codes). Flutter is 82 % of B positives and 5 % of A positives. The paper discloses and tests an AF-only label; the AF-only B→A result (80.5 %) must be reported *with* the caveat that it removes the flutter ECGs from B's training and from the evaluation.
3. **Generalisation claim:** two datasets only; East-Asian vs. European; no external third dataset (e.g. no CPSC/Georgia/PhysioNet-2020 collection could be used here).
4. **Fold dependence in PTB-XL** (9 vs. 10) — acknowledged; noted that only the validated folds can be used for evaluation.
5. Prevalence sweep resamples with replacement from the target test set; with 157 positives it cannot represent real low-prevalence settings (1 %) — only a model-based extrapolation.

## Recommendation
Major revision (1), minor otherwise.

## Author response / changes made
* (1) **New experiment added**: `label='afafl_noprec'` removes B records without valid precordial leads from all B partitions (same split permutation); ResNet-1D A→B and B→A, seeds 11/22/33; results are in Supplementary Table S2 / `table_variants` ("excluding B records without precordial leads") and discussed in Results (see below for outcome).
* (2) Results text already presents AF-only numbers as secondary; Limitations (2) now also says the AF-only analysis changes both training and evaluation populations.
* (5) Prevalence-sweep limitation added to Methods ("resampled with replacement; extrapolation").
