# Review 8 — Reviewer #8 (competing researcher in AI-ECG dataset shift)

## Critique
1. **"Your simple RR-feature baseline holds sensitivity B→A while your CNN does not — is the CNN even needed?"** The paper compared them only at their own source-selected thresholds (GBM: sens 96.8 %, spec 80.6 %; ResNet: 85.7 %, 99.0 %). That is an unfair comparison of operating points, not of models. *(Verified weakness.)* I computed sensitivity at matched target specificity from the stored logits (`table_sens_at_fixed_spec.csv`): at 99 % specificity B→A, ResNet-1D 85.5 %, GBM 41.6 %; A→B 70.3 % vs 46.8 %; at 95 %, B→A 91.8 % vs 85.1 %, A→B 92.7 % vs 76.1 %. So the ResNet is clearly the better detector; the GBM "holds sensitivity" only by operating at a much higher alert rate.
2. **Only one test-time-adaptation technique (AdaBN)** and no fine-tuning with a few labels (e.g. last-layer re-training). The paper should say that T4 (threshold only) is *not* the best possible use of local labels.
3. **Single architecture family for the main result**; fine, but the TinyCNN AdaBN result (A→B sensitivity falls to 87.9 %) shows model dependence — the headline "AdaBN helps B→A" is therefore a statement about ResNet-1D.
4. **Threshold rule:** 95 % sensitivity on a source validation split with ≈156 positives (A) is noisy; a more conservative rule (lower confidence bound) might transport better. Not tested.
5. **Preprint comparison:** the paper cannot claim to beat Xu 2026; it does not.

## Recommendation
Major revision for (1); (2)–(4) belong in limitations.

## Author response / changes made
* (1) Added matched-specificity comparison to Results (one sentence + Supplementary Table S11) and rewrote the sentence on the RR-feature baseline so that it no longer implies the baseline "transports better".
* (2),(3),(4) Added to Limitations: only threshold-level use of local labels, no fine-tuning or other TTA methods; AdaBN result specific to the architectures tested; no confidence-bound threshold rule evaluated.
