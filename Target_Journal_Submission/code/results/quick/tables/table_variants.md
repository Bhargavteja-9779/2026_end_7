| Direction | Variant | n | AUROC target | AUPRC target | Sens T0 (%) | FPR T0 (%) | |gap| T0 (pp) | |gap| T2-EM (pp) | |gap| T2-HDy (pp) | π̂ EM (%) | π̂ HDy (%) | π true (%) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PTB-XL → Chapman/Ningbo | Full model | 1 | 0.930 | 0.732 | 94.9 | 22.7 | 0.1 | 0.6 | 1.3 | 29.9 | 29.0 | 22.0 |
| PTB-XL → Chapman/Ningbo | − per-record z-score | 1 | 0.879 | 0.644 | 92.2 | 34.9 | 2.8 | 4.6 | 5.1 | 26.2 | 25.7 | 22.0 |
| PTB-XL → Chapman/Ningbo | 50 % training data | 1 | 0.832 | 0.537 | 91.8 | 40.3 | 3.2 | 2.8 | 2.5 | 24.8 | 26.2 | 22.0 |
| PTB-XL → Chapman/Ningbo | 25 % training data | 1 | 0.763 | 0.398 | 93.4 | 52.8 | 1.6 | 0.7 | 0.7 | 27.5 | 28.7 | 22.0 |
| PTB-XL → Chapman/Ningbo | AF-only label (secondary analysis) | 1 | 0.938 | 0.328 | 96.7 | 24.7 | 1.7 | 1.7 | 1.1 | 17.4 | 15.0 | 4.5 |
| PTB-XL → Chapman/Ningbo | − B records without precordial leads | 1 | 0.932 | 0.728 | 94.7 | 21.4 | 0.3 | 0.9 | 1.1 | 28.2 | 27.1 | 21.6 |
| PTB-XL → Chapman/Ningbo | TinyCNN | 1 | 0.805 | 0.458 | 97.2 | 56.7 | 2.2 | 2.2 | 2.2 | 40.0 | 39.5 | 22.0 |
| PTB-XL → Chapman/Ningbo | Inception-lite | 1 | 0.860 | 0.562 | 93.5 | 37.3 | 1.5 | 4.3 | 2.5 | 17.5 | 22.2 | 22.0 |
| PTB-XL → Chapman/Ningbo | RR features + GBM | 1 | 0.936 | 0.825 | 91.4 | 15.4 | 3.6 | 3.6 | 4.8 | 24.6 | 22.8 | 22.0 |
| PTB-XL → Chapman/Ningbo | RR features + LR | 1 | 0.928 | 0.826 | 90.7 | 16.3 | 4.3 | 3.5 | 4.9 | 23.4 | 20.6 | 22.0 |
| Chapman/Ningbo → PTB-XL | Full model | 1 | 0.918 | 0.491 | 91.1 | 23.6 | 3.9 | 9.0 | 3.9 | 8.7 | 16.1 | 7.5 |
| Chapman/Ningbo → PTB-XL | − per-record z-score | 1 | 0.881 | 0.406 | 86.0 | 29.4 | 9.0 | 16.0 | 12.8 | 9.8 | 13.2 | 7.5 |
| Chapman/Ningbo → PTB-XL | 50 % training data | 1 | 0.832 | 0.275 | 96.8 | 57.3 | 1.8 | 1.2 | 1.8 | 42.1 | 48.5 | 7.5 |
| Chapman/Ningbo → PTB-XL | 25 % training data | 1 | 0.821 | 0.236 | 95.5 | 56.6 | 0.5 | 3.9 | 0.5 | 0.0 | 29.8 | 7.5 |
| Chapman/Ningbo → PTB-XL | AF-only label (secondary analysis) | 1 | 0.854 | 0.290 | 88.8 | 33.2 | 6.2 | 9.5 | 12.1 | 18.2 | 15.7 | 7.3 |
| Chapman/Ningbo → PTB-XL | − B records without precordial leads | 1 | 0.937 | 0.574 | 89.8 | 17.0 | 5.2 | 10.3 | 9.0 | 9.5 | 11.6 | 7.5 |
| Chapman/Ningbo → PTB-XL | TinyCNN | 1 | 0.879 | 0.355 | 94.3 | 43.9 | 0.7 | 3.3 | 3.3 | 32.8 | 33.3 | 7.5 |
| Chapman/Ningbo → PTB-XL | Inception-lite | 1 | 0.899 | 0.394 | 96.2 | 37.2 | 1.2 | 1.4 | 0.5 | 15.8 | 23.0 | 7.5 |
| Chapman/Ningbo → PTB-XL | RR features + GBM | 1 | 0.959 | 0.688 | 96.8 | 21.1 | 1.8 | 1.8 | 1.8 | 8.4 | 8.3 | 7.5 |
| Chapman/Ningbo → PTB-XL | RR features + LR | 1 | 0.944 | 0.670 | 97.5 | 56.8 | 2.5 | 2.5 | 2.5 | 6.2 | 7.3 | 7.5 |
