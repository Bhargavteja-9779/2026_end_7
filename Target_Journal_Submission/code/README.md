# Transport of a screening operating point for AF/flutter ECG detection across two public 12-lead datasets

Code, protocol and results behind the manuscript *(see `../manuscript/`)*. Everything numeric in the manuscript is produced by this repository
(`results/full/metrics.json`, `statistics.json`, `raw_results.csv`, `tables/`, `figures/`).

## What the study asks
A source-trained AF/atrial-flutter detector gets a screening threshold τₛ (sensitivity ≥ 0.95 on source validation). What happens to sensitivity,
specificity, PPV and flag-rate when it is deployed at a different site, and can *unlabelled* target ECGs (AdaBN, prevalence estimation + flag-rate matching)
or a handful of *labelled* target ECGs repair the operating point? Protocol, hypotheses and the two amendments: `experiments/protocol.md`.

## Data (public, CC BY 4.0, PhysioNet)
* **PTB-XL v1.0.3** – 21,799 ECGs; the 21,030 with a rhythm statement (18,269 patients) are used. <https://physionet.org/content/ptb-xl/1.0.3/>
* **Georgia (Emory) 12-lead database**, PhysioNet/CinC Challenge 2020 v1.0.2 – third, exploratory test site added by protocol Amendment 3 (10,292 parsed, 91 duplicates removed). `scripts/download_georgia.py`, `src/data/georgia.py`.
* **Chapman-Shaoxing + Ningbo "ecg-arrhythmia" v1.0.0** – 45,152 ECGs (45,150 parsed, 87 exact duplicates removed). <https://physionet.org/content/ecg-arrhythmia/1.0.0/>

## Install
```bash
python -m venv .venv && source .venv/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cpu     # or the CUDA/MPS build
pip install -r requirements.txt
```
Hardware: CPU, CUDA or Apple-MPS are detected automatically (`src/training/train.py:get_device`). The full study was run on 4 CPU cores (≈ 6–7 h in total).

## Reproduce
```bash
python run_all.py --mode quick      # ~15 min, tiny subsets, verifies the whole pipeline (numbers are NOT scientific results)
python run_all.py --mode full       # full study: downloads data (≈ 6 GB), trains 76 models, runs statistics, figures, tables
```
`run_all.py` steps: download + cache → leakage audit → unit tests → training (`experiments/run_training.py`) → robustness (`experiments/run_robustness.py`) →
tables/statistics/figures (`experiments/make_report.py`). Training jobs are resumable (a job is skipped when its logits exist).
Full mode also runs the Amendment-3 analyses (`run_risk_analyses.py` extended B→A test, joint threshold bootstrap, T6, clinical table; `run_third_site.py` Georgia; `run_determinism_check.py`; `make_extra_figures.py`).
The manuscript and supplement are rebuilt with `python scripts/build_manuscript.py --res results/full --out ../manuscript` and `python scripts/build_supplement.py`. `scripts/refresh_adapt.py` is a one-off migration script used for protocol Amendment 2 (guarded: it refuses to run unless `ALLOW_REFRESH=1`, because re-running it overwrites the archived pre-amendment logits) (documented in `experiments/protocol.md`).

## Layout
`config/default.yaml` (all settings, seeds) · `src/data` (download/prepare/splits) · `src/preprocessing` (z-score, R-peaks, RR features) · `src/models` (ResNet-1D, TinyCNN, Inception-lite, RR-feature baselines) ·
`src/training` · `src/evaluation` (metrics, label-free strategies, robustness) · `src/statistics` (paired cluster bootstrap, McNemar, Holm) · `src/visualization` · `tests/` · `scripts/` · `results/<mode>/`.

## Determinism
Seeds are fixed in `config/default.yaml` (model seeds 11/22/33/44/55; B split seed 20260101; Georgia split seed 20260102). **Re-training with the same seed does not reproduce scores bit-for-bit** (CPU threading; `experiments/run_determinism_check.py`, Supplementary Table S16): AUROC agreed to ≤ 0.0004 but single-model sensitivity at the source threshold differed by up to 3.8 pp, so the study uses five seeds and the released per-ECG scores (`results/logits/`) are the reference from which all tables are computed.

## Known limitations of the data (also in the paper)
Chapman/Ningbo has no patient IDs and is label-ordered/enriched (see `results/full/leakage_audit.json`); its positives are mostly atrial flutter (primary label = AF **or** flutter; AF-only is a secondary analysis).
