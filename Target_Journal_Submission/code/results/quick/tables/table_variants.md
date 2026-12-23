| Direction | Variant | n | AUROC target | AUPRC target | Sens T0 (%) | FPR T0 (%) | |gap| T0 (pp) | |gap| T2-EM (pp) | |gap| T2-HDy (pp) | π̂ EM (%) | π̂ HDy (%) | π true (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PTB-XL → Chapman/Ningbo | Full model | 1 | 0.930 | 0.720 | 94.7 | 22.8 | 0.3 | 0.7 | 1.4 | 31.2 | 29.8 | 21.3 |
| PTB-XL → Chapman/Ningbo | − per-record z-score | 1 | 0.879 | 0.619 | 92.8 | 34.8 | 2.2 | 3.4 | 3.8 | 27.6 | 26.5 | 21.3 |
| PTB-XL → Chapman/Ningbo | 50 % training data | 1 | 0.831 | 0.518 | 91.9 | 39.8 | 3.1 | 2.6 | 1.8 | 25.9 | 27.1 | 21.3 |
| PTB-XL → Chapman/Ningbo | 25 % training data | 1 | 0.766 | 0.382 | 93.4 | 52.0 | 1.6 | 1.0 | 1.0 | 28.0 | 28.9 | 21.3 |
| PTB-XL → Chapman/Ningbo | AF-only label (secondary analysis) | 1 | 0.938 | 0.338 | 96.1 | 24.5 | 1.1 | 1.1 | 0.5 | 17.8 | 15.5 | 4.5 |
| PTB-XL → Chapman/Ningbo | TinyCNN | 1 | 0.801 | 0.440 | 97.2 | 56.8 | 2.2 | 2.2 | 1.8 | 41.9 | 40.8 | 21.3 |
| PTB-XL → Chapman/Ningbo | Inception-lite | 1 | 0.859 | 0.540 | 94.4 | 36.6 | 0.6 | 3.3 | 2.0 | 18.7 | 23.2 | 21.3 |
| PTB-XL → Chapman/Ningbo | RR features + GBM | 1 | 0.946 | 0.843 | 93.0 | 15.5 | 2.0 | 2.0 | 3.1 | 26.5 | 24.8 | 21.3 |
| PTB-XL → Chapman/Ningbo | RR features + LR | 1 | 0.931 | 0.829 | 91.0 | 16.6 | 4.0 | 3.2 | 4.5 | 25.0 | 22.0 | 21.3 |
| Chapman/Ningbo → PTB-XL | Full model | 1 | 0.915 | 0.483 | 86.6 | 16.5 | 8.4 | 18.6 | 9.0 | 2.7 | 8.7 | 7.5 |
| Chapman/Ningbo → PTB-XL | − per-record z-score | 1 | 0.861 | 0.380 | 86.6 | 35.2 | 8.4 | 11.6 | 12.2 | 10.2 | 9.9 | 7.5 |
| Chapman/Ningbo → PTB-XL | 50 % training data | 1 | 0.860 | 0.319 | 95.5 | 46.5 | 0.5 | 4.6 | 0.1 | 23.7 | 35.8 | 7.5 |
| Chapman/Ningbo → PTB-XL | 25 % training data | 1 | 0.823 | 0.258 | 94.9 | 58.3 | 0.1 | 5.8 | 0.1 | 0.0 | 34.2 | 7.5 |
| Chapman/Ningbo → PTB-XL | AF-only label (secondary analysis) | 1 | 0.866 | 0.305 | 92.8 | 36.8 | 2.2 | 8.2 | 6.8 | 18.7 | 20.0 | 7.3 |
| Chapman/Ningbo → PTB-XL | TinyCNN | 1 | 0.887 | 0.415 | 94.9 | 42.8 | 0.1 | 3.9 | 3.9 | 20.8 | 24.3 | 7.5 |
| Chapman/Ningbo → PTB-XL | Inception-lite | 1 | 0.908 | 0.431 | 96.2 | 34.9 | 1.2 | 0.1 | 0.1 | 18.5 | 21.8 | 7.5 |
| Chapman/Ningbo → PTB-XL | RR features + GBM | 1 | 0.964 | 0.741 | 96.8 | 19.7 | 1.8 | 0.5 | 0.5 | 7.3 | 7.4 | 7.5 |
| Chapman/Ningbo → PTB-XL | RR features + LR | 1 | 0.949 | 0.678 | 98.1 | 51.4 | 3.1 | 3.1 | 3.1 | 5.3 | 6.7 | 7.5 |
