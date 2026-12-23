# Review 1 — Reviewer #1 (general, senior cardiac-electrophysiology / ML reviewer)

**Manuscript state reviewed:** first complete draft (18 pages).

## Summary of the submission
Two public 12-lead datasets, two directions, a ResNet-1D whose 95 %-sensitivity threshold is fixed on source validation; the paper asks whether sensitivity/alert burden transport, whether prevalence shift explains the change, whether label-free repairs help, and how many local labels are needed.

## Major concerns
1. **Sentence-level claims vs. figures.** Figure 3's caption said "mean of five seeds with 95 % bootstrap intervals". I checked `plots.py::fig_transfer`: the error bars are the SD over seeds. The caption was wrong. *(Verified defect.)*
2. **Title over-reach.** "Survive a change of ECG cohort" generalises from one pair of cohorts. Needs hedging in title or abstract.
3. **B→A is carried by 157 test positives.** The abstract gave a point estimate without saying that the interval spans 80–91 %; the abstract does give the CI but the Conclusion should say the magnitude is fold-dependent (it does) — check consistency.
4. **"Screening" language.** Neither dataset is a screening population; B is an enriched arrhythmia cohort (21.8 % prevalence).
5. **Clinical message for a clinical journal.** The Discussion's clinical paragraph is thin.

## Minor
Equation numbering; abbreviations (AFL, FRM) defined; "Table 1" row on duplicates is helpful.

## Recommendation
Major revision.

## Author response / changes made
* (1) Fixed: caption now says mean ± SD over seeds; bootstrap intervals are quoted in the text. Robustness figure caption likewise.
* (2) Title kept (question form) but abstract Conclusion and Limitations now state two cohorts only; limitation (1) lists this.
* (3) Verified the Conclusion states fold dependence; fold-swap numbers are computed in the text, not typed.
* (4) Added to limitation (12): neither dataset is a screening population; "screening threshold" = high-sensitivity operating point.
* (5) Clinical paragraph rewritten with quantified numbers (250 labelled ECGs ≈ 20–50 positives; B→A 1,000 labels still leave 5.8 pp).
