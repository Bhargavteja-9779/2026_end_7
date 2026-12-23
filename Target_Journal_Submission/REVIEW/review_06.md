# Review 6 — Reviewer #6 (computational cost, practicality)

## Checks I made
* `table_efficiency`: ResNet-1D 206 k parameters, 26.3 M MACs/ECG, CPU latency 1.27 ms at batch 1 (4 cores), 272 s training/model (CPU); TinyCNN 21.6 k, 3.2 M MACs, 0.34 ms; Inception-lite 19.6 k, 9.6 M MACs; RR-GBM 1.4 ms (includes R-peak detection).
* Total compute: 76 + 6 neural/classical jobs ≈ 6–7 h on 4 cores; label-budget bootstrap (200 draws × 7 k × seeds) takes seconds per seed.
* Memory: 15 GB machine, one OOM before the process-wide signal cache was introduced (documented).

## Concerns
1. The paper's cost claims are limited to a table; no statement of total compute. Add (reproducibility).
2. Efficiency matters here only as "deployment is cheap; the burden is data/labels, not compute" — the manuscript should say so rather than ranking models by latency.
3. The full pipeline is not reproducible on a laptop without ≈6 h; quick mode exists and passes tests.
4. Per-seed training time variability (±27 s) fine.

## Recommendation
Minor revision.

## Author response / changes made
* Supplementary S6 caption now states hardware (4 CPU cores) and S6 (Reproduction) states ≈6 h for full mode and minutes for quick mode.
* Discussion's clinical paragraph keeps the point that the burden is local labelling, not compute.
