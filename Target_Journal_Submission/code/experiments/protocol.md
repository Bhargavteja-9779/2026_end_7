# Pre-specified experimental protocol (written before any model was trained)

Date written: 2026-12-23. Frozen choices below were made before inspecting any model output.

## Problem
Binary detection of atrial fibrillation or flutter (AF/AFL) from a 10-s 12-lead ECG resampled to 100 Hz,
and **what happens to the deployed operating point when the detector moves to another hospital/dataset**.

## Sites
* **A = PTB-XL v1.0.3** (Germany, 1989–96, Schiller devices). 21,030 records with a rhythm statement, 1,570 AF/AFL (7.47 %).
  Patient-disjoint authors' folds verified: no patient appears in more than one fold.
* **B = Chapman-Shaoxing + Ningbo "ecg-arrhythmia" v1.0.0** (China, 500 Hz → 100 Hz). Patient identifiers are *not* released.

## Splits (fixed a priori)
| Direction | Train | Source-val (threshold selection, early stopping) | Target adaptation pool (labels hidden) | Target test |
|---|---|---|---|---|
| A→B | A folds 1–8 | A fold 9 | B random 15 % | B random 15 % |
| B→A | B random 60 % (capped at 16,832 records = size of A train after rhythm-label filtering, stratified) | B random 10 % | A fold 9 (see Amendment 2; originally folds 1–8) | A fold 10 |
| A→A (internal reference) | A folds 1–8 | A fold 9 | – | A fold 10 |
| B→B (internal reference) | as B→A | as B→A | – | B random 15 % |
B split seed = 20260101. B has no patient ID, so same-site B results are an upper bound and no headline claim relies on them.
Adaptation pool and test set are always disjoint.

## Seeds (predefined, not chosen after results)
Model seeds: 11, 22, 33, 44, 55 (main model); 11, 22, 33 (secondary models/ablations).

## Operating point (primary)
Threshold τ_s = lowest false-positive rate threshold on **source validation** that reaches sensitivity ≥ 0.95 (screening-oriented).
Sensitivity targets 0.90 and 0.98 are reported as sensitivity analyses only.

## Models (trained on source only)
M0 RR-irregularity features + logistic regression · M1 same features + histogram gradient boosting · M2 tiny CNN · M3 ResNet-1D (main) · M4 Inception-lite 1-D.
Input normalisation per record and lead (z-score) for all neural models.

## Deployment strategies compared (all use the *same trained network*)
T0 source threshold unchanged · T1 AdaBN (re-estimate BatchNorm statistics on the unlabeled adaptation pool; τ_s kept) ·
T2 flag-rate matching (FRM): estimate target prevalence π̂ without labels, predict the flag-rate r = π̂·sens_s + (1−π̂)·fpr_s that label-shift would imply, set τ so the target flag-rate equals r ·
T3 AdaBN + FRM · T4(k) threshold re-chosen on k labelled target records (k = 10…1000, 200 random draws each) · T5 oracle threshold on the whole labelled adaptation pool.
Prevalence estimators for T2: EM prior update (Saerens 2002) on temperature-scaled scores, HDy (Hellinger distance on score histograms, González-Castro 2013), BBSE (Lipton 2018); oracle π (ablation only).

## Research questions and pre-specified hypotheses
* **RQ1** Does the source-selected operating point survive transfer? H1: in ≥ 1 direction target sensitivity at τ_s is > 5 percentage points below 0.95.
* **RQ2** Is cross-site degradation explained by label (prevalence) shift? H2: even with the *true* target prevalence and source sens/spec, the label-shift model mis-predicts target PPV by > 5 pp (i.e. conditional shift matters).
* **RQ3** Can unlabeled target data repair the operating point? H3: FRM (T2) reduces |sensitivity − 0.95| relative to T0 in both directions.
* **RQ4** How many labelled target ECGs are needed before local threshold selection beats label-free repair? Report k* (smallest k with lower median |sens − 0.95| than T2), with distribution over draws.
* **RQ5** Are conclusions robust to noise, lead reduction, less training data, other model families and other sensitivity targets?
Negative outcomes of any hypothesis will be reported as such.

## Statistics
Paired bootstrap over test records (2,000 resamples; clustered by patient for A) for differences between strategies on the seed-averaged score;
across-seed mean ± SD; McNemar for paired decisions on the same records; Holm correction across the pre-specified comparisons; effect sizes are absolute differences in percentage points.
Wilcoxon over 5 seeds cannot reach p < 0.05 two-sided (min p = 0.0625) and is therefore not used as a test of significance.

## Leakage audit items
Exact-duplicate signals (hash) within and across sites · patient overlap A folds (none) · B patient overlap unknowable (stated as limitation) ·
normalisation uses only the record itself (no dataset statistics) · thresholds from source-val only · adaptation statistics from adaptation pool only · test never touched for any selection.

## Amendment 1 (2026-12-23, before any model was trained; made after auditing the label composition of the two sites)
Audit facts: PTB-XL positives are 96 % AF (AFIB 1,514; AFLT 73; 17 both), whereas Chapman-Shaoxing/Ningbo positives are 82 % atrial flutter (AF 1,780; AFL 8,060; no overlap).
Record-ID blocks in B are strongly label-ordered (one decile 100 % positive, the last five deciles 0 % positive), so B is an enriched, source-heterogeneous collection, not a consecutive-clinic sample.
970 B records have flat (absent) precordial leads and 1.2 % AF/AFL prevalence versus 22.2 % in the remainder.
Consequences, decided before training:
1. The frozen primary label (AF **or** flutter positive) is kept; hypotheses H1–H4 are unchanged.
2. A **secondary analysis with the AF-only label** is added (positive = AF; records with flutter but no AF are removed from all partitions; partition membership is identical to the primary analysis). It isolates prevalence shift from positive-class composition shift. Main model only, seeds 11/22/33, both cross directions.
3. Subtype-stratified sensitivity (AF vs flutter) is reported for the primary analysis.
4. A sensitivity analysis excluding B records without precordial leads is added.
5. Two B records could not be parsed (JS01052: corrupt header; JS23074: failed integrity check) and were dropped; 45,150 retained.

## Amendment 2 (2026-12-23; made AFTER a preliminary look at the 5-seed B→A main results — disclosed)
Observation: in B→A the oracle threshold (T5, labels from the whole adaptation pool = PTB-XL folds 1–8) reached only 88.5 % sensitivity on fold 10 instead of ≈ 95 %.
Dataset metadata check (`validated_by_human` in `ptbxl_database.csv`): folds 9 and 10 are 100 % human-validated, folds 1–8 only 64–68 %; non-validated records have higher AF prevalence (9.3 % vs 6.5 %).
So labels in folds 1–8 come from a different (partly automatic) labelling regime than the test fold, which makes an adaptation pool drawn from folds 1–8 an unfair source of target labels/statistics.
Change: **PTB-XL adaptation pool when PTB-XL is the target = fold 9** (validated, disjoint from test fold 10, 2,100 records, ≈ 157 positives). Label-budget draws are limited to k ≤ 1,000. No model was retrained: only adaptation-dependent outputs (adaptation-pool scores, AdaBN statistics) were recomputed from saved checkpoints (`scripts/refresh_adapt.py`).
The source-side choices (A train = folds 1–8, A validation = fold 9, A test = fold 10) are unchanged. The earlier B→A numbers with folds 1–8 are retained in `results/full/prelim_adapt_folds1to8/` for transparency.

## Amendment 3 (2026-12-23; written BEFORE any Georgia data were opened or scored) — third-site generalisation check, no retraining
Motivation: reviewer-style criticism that two datasets cannot support a generalisation statement. Scope: **exploratory, secondary**; no new hypothesis test is claimed.
* Third site G = Georgia (Emory) 12-lead database, PhysioNet/CinC Challenge 2020 release 1.0.2 (CC BY 4.0), same SNOMED label rule (164889003 or 164890007), 500 Hz → 100 Hz by the same polyphase decimation, same per-record z-score. Records with invalid length/lead count/non-finite samples are dropped and counted; exact duplicate signals are removed (first kept). No patient identifiers exist.
* Split: random 50/50 adaptation/test with seed 20260102 (fixed here, before inspection). No G record is used for training or for source thresholds.
* Models: the already trained ResNet-1D models (A-trained and B-trained, 5 seeds each; checkpoints unchanged). Source thresholds τ_s come from each model's own source validation split (unchanged). Strategies T0–T5 are evaluated as in the main study; label-budget draws use the G adaptation half.
* Outcomes are descriptive (means over seeds, cluster-bootstrap CIs with records as clusters). Directions are named A→G and B→G.
Additional analyses added in the same revision round (post hoc, labelled as such in the paper): (i) **extended B→A test** on all human-validated PTB-XL records outside fold 9 (fold 9 remains the adaptation pool; no model retrained); (ii) **threshold-estimation variance**: re-selecting τ_s on 1,000 cluster-bootstrap resamples of the source validation split; (iii) **T6(k)**: AdaBN scores plus a labelled threshold from k target ECGs; (iv) clinical-consequence table per 1,000 ECGs; (v) a from-scratch determinism check of one A→B and one B→A model.
