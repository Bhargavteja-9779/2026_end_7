# Review 2 — Reviewer #2 (novelty and prior art)

## Assessment of novelty
Components are all known: EM prior shift (Saerens 2002), BBSE (Lipton 2018), bias-corrected calibration+EM (Alexandari 2020), HDy (González-Castro 2013), AdaBN (Li 2018). "Flag-rate matching" is a composition. Closest prior work I could identify: Xu 2026 (arXiv:2612.31938) on label-efficient cross-hospital 12-lead adaptation; Leinonen 2024 on multi-source CV (optimistic within-source estimates); RLSbench 2023 on label-shift methods under conditional shift (non-ECG).

## Major concerns
1. **"We found no study that…" in the Introduction** is a four-part conjunction. It is acceptable only because the search scope is stated; the claim must stay qualified. Also state that Google Scholar/IEEE Xplore were not searchable.
2. **FRM must not be presented as a method contribution.** The paper says so (Methods) — keep.
3. **Is the decomposition into "prevalence vs conditional" new?** It is standard in dataset-shift theory; the novelty is the operating-point-specific, pre-specified empirical application. The paper should not call it a "decomposition" as if a new estimator: it is a model-based test (eq. 2 vs observed PPV).
4. **Missing related work on AF/flutter composition across datasets** (Sensors 2026, cross-dataset flutter augmentation; Sensors 2026 unified multi-dataset training) — relevant to the AF-vs-flutter composition finding.
5. I could not verify the preprint's results; do not characterise them beyond the abstract.

## Recommendation
Minor-to-major revision; novelty is **modest and honestly framed**; reject-risk at a high-novelty clinical journal is real.

## Author response / changes made
* (1) Search scope sentence retained, wording "not a claim that no such work exists" retained.
* (3) Wording changed in the Discussion to "a quantitative, directional and pre-specified assessment" (the word "decomposition" is kept only in internal documents). 
* (4) Sensors-2026 papers were verified via Crossref (references_verified_pass3.json) but are not yet cited in the text — added to the Introduction/Discussion is **optional**; recorded as a minor residual (see final audit).
* (5) The Discussion states that the preprint's method was not reproduced.
