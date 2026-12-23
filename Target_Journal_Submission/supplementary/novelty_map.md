# Novelty map (internal; conservative)

| Existing work | Contribution |
|---|---|
| Saerens 2002; Lipton 2018; Alexandari 2020; González-Castro 2013 | Estimators of target prevalence / prior-shift correction (EM, BBSE, HDy) |
| Li 2018 (AdaBN) | Label-free BatchNorm statistic adaptation |
| Xu 2026 (arXiv) | Cross-hospital 12-lead adaptation with scarce local labels under a false-alarm budget |
| Multi-source CV 2024 | Within-source evaluation over-estimates deployment accuracy |
| RLSbench 2023 | Label-shift methods degrade under conditional shift (non-ECG) |
| **This study** | Not a new algorithm. (1) Pre-specified decomposition of how a *source-selected screening operating point* transports across two public 12-lead sites in both directions, with explicit audit of prevalence, positive-class composition (AF vs flutter) and data artefacts; (2) a head-to-head, label-free versus label-budget comparison on the *same* models with paired cluster-bootstrap statistics; (3) an answer to "how many local labels are needed". The flag-rate-matching rule (FRM) is a direct composition of existing prevalence estimators with quantile thresholding and is presented as a transparent baseline, not as a novel method. |

**Honest assessment:** methodological novelty is low; the contribution is empirical and protocol-level. A reviewer may judge it incremental. This is carried into the rejection-risk report.
