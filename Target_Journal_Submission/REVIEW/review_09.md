# Review 9 — Associate Editor (scope, significance, readiness)

## Assessment
* **Scope:** AI-ECG and AF detection are in scope for Europace (e.g. Naderi 2026 in Europace evaluates a deep ECG model with external testing). The paper is, however, a methodological/clinical-validation study on public data; there is no clinical outcome, no prospective data and no EP-practice context. Risk: "better suited to a digital-health or informatics journal".
* **Significance:** useful, practical message ("verify the threshold locally; prevalence correction is not enough"). The negative result on label-free repair is valuable but incremental.
* **Evidence quality:** pre-specified, audited, multi-seed, paired CIs; main weakness is the small B→A test set (157 positives) and the dependence on fold choice. The fold-swap result halves the headline effect (9.3 → 3.8 pp); the abstract's Conclusion handles this, but the abstract's Results lead with the larger number.
* **Transparency:** protocol amendments, one made after peeking, are disclosed; the follow-up showed it did not matter. Good.
* **Timing/process:** the user-imposed ≤72-day acceptance cap cannot be guaranteed: measured median time received→accepted for Europace research papers is 76 d (IQR 54–96; 45 % ≤72 d). The submission should be described to the authors as *plausible* but not assured within 72 days.

## Requests
1. State in the abstract that B→A rests on 157 positives and that the shortfall ranged 3.8–9.3 pp depending on the PTB-XL fold used.
2. Add a short clinical-translation statement and key messages.
3. Make the cover letter candid about scope risk.

## Recommendation
Major revision before submission; submit only if the authors accept scope risk.

## Author response / changes made
* (1) Abstract Methods-and-results now includes the fold-swap range and the number of positives; Conclusion unchanged. (2) Key messages added. (3) Cover letter states the limitations and the modest novelty (already) and now adds "we are aware the work is a methodological validation study".
