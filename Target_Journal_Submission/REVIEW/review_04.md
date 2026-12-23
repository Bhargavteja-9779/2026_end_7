# Review 4 — Reviewer #4 (ML methodology; code vs. paper)

## Checks I made (code ↔ text)
| Paper statement | Code location | Result |
|---|---|---|
| ResNet-1D widths 24/48/64/96, ~206 k params, 26 M MACs | `nets.py`, `count_macs`, `table_efficiency` | match |
| AdamW, lr 2e-3, one-cycle, bs 128, 12 epochs | `train.py` L23–28 | match; **weight decay 0.01, pct_start 0.2, dropout 0.2, noise SD 0.05, shifts ±100 samples were not in the text** |
| epoch selection by source-val AUPRC | `train.py` L49 | match |
| per-record z-score (no dataset statistics) | `signal.py::zscore_records` | match |
| T1: τ_s applied to adapted network | `strategy_thresholds` | match (clarified in text) |
| T3: π̂ from adapted scores, Se_s/FPR_s from unadapted source network | same | match (was not stated) |
| T4: 200 draws, fall back to τ_s if no positive | `adaptation.labelled_threshold` | match |
| k* definition | text said median; code uses mean | **disagreement — disclosed** |
| temperature scaling on source val for EM/HDy | `fit_temperature` | match |

## Major concerns
1. Undocumented hyper-parameters (above).
2. **AdaBN in B→A uses the whole fold-9 pool** (≈2,100 ECGs) and the same pool is used unlabeled; no leakage into test but state size.
3. **Early stopping on source validation and τ_s selection on the same split** makes source-validation sensitivity exactly 95 % by construction (optimistic): the paper shows same-site test sensitivity to quantify this (added).
4. Lead-reduction experiment on a 12-lead network is a degraded-input test, not a single-lead model — correctly worded; keep.
5. No hyper-parameter search was done; hence "no tuning on target data" holds. State.

## Recommendation
Minor revision.

## Author response / changes made
* (1) Added all hyper-parameters to Methods. (3) Same-site references reported. (4)/(5) wording kept; "no hyper-parameter search" is true — one configuration, chosen a priori — now stated in Limitations (11).
* k* definition disagreement is stated in Methods and Limitations (8).
