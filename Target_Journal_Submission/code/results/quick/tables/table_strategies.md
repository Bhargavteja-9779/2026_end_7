| Direction | Model | Strategy | π̂ (%) | Sens (%) | Spec (%) | PPV (%) | Flag rate (%) | |Sens−0.95| (pp) |
|---|---|---|---|---|---|---|---|---|
| PTB-XL → Chapman/Ningbo | resnet1d | T0 source threshold | – | 94.9 | 77.3 | 54.1 | 38.6 | 0.1 |
| PTB-XL → Chapman/Ningbo | resnet1d | T1 AdaBN | – | 78.4 | 88.9 | 66.6 | 25.9 | 16.6 |
| PTB-XL → Chapman/Ningbo | resnet1d | T2 FRM (EM) | 29.9 | 94.4 | 78.2 | 54.9 | 37.8 | 0.6 |
| PTB-XL → Chapman/Ningbo | resnet1d | T2 FRM (HDy) | 29.0 | 93.7 | 79.0 | 55.7 | 37.0 | 1.3 |
| PTB-XL → Chapman/Ningbo | resnet1d | T2 FRM (BBSE) | 31.0 | 94.9 | 77.3 | 54.0 | 38.6 | 0.1 |
| PTB-XL → Chapman/Ningbo | resnet1d | T2 FRM (oracle π; ablation) | 21.4 | 86.5 | 85.7 | 63.0 | 30.1 | 8.5 |
| PTB-XL → Chapman/Ningbo | resnet1d | T3 AdaBN + FRM (EM) | 12.1 | 71.7 | 90.6 | 68.2 | 23.1 | 23.3 |
| PTB-XL → Chapman/Ningbo | resnet1d | T3 AdaBN + FRM (HDy) | 14.1 | 75.4 | 89.7 | 67.4 | 24.6 | 19.6 |
| PTB-XL → Chapman/Ningbo | resnet1d | T5 full-pool labelled threshold | 21.4 | 94.4 | 78.0 | 54.7 | 37.9 | 0.6 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | T0 source threshold | – | 91.4 | 84.6 | 62.6 | 32.1 | 3.6 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | T2 FRM (EM) | 24.6 | 91.4 | 84.6 | 62.6 | 32.1 | 3.6 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | T2 FRM (HDy) | 22.8 | 90.2 | 86.1 | 64.6 | 30.7 | 4.8 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | T2 FRM (BBSE) | 24.6 | 91.5 | 84.6 | 62.6 | 32.1 | 3.5 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | T2 FRM (oracle π; ablation) | 21.4 | 88.6 | 87.2 | 66.1 | 29.5 | 6.4 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | T5 full-pool labelled threshold | 21.4 | 94.5 | 73.3 | 49.9 | 41.6 | 0.5 |
| PTB-XL → Chapman/Ningbo | hrv_lr | T0 source threshold | – | 90.7 | 83.7 | 61.0 | 32.6 | 4.3 |
| PTB-XL → Chapman/Ningbo | hrv_lr | T2 FRM (EM) | 23.4 | 91.5 | 82.1 | 59.0 | 34.1 | 3.5 |
| PTB-XL → Chapman/Ningbo | hrv_lr | T2 FRM (HDy) | 20.6 | 90.1 | 84.6 | 62.2 | 31.8 | 4.9 |
| PTB-XL → Chapman/Ningbo | hrv_lr | T2 FRM (BBSE) | 21.6 | 90.7 | 83.7 | 61.0 | 32.6 | 4.3 |
| PTB-XL → Chapman/Ningbo | hrv_lr | T2 FRM (oracle π; ablation) | 21.4 | 90.4 | 83.8 | 61.1 | 32.6 | 4.6 |
| PTB-XL → Chapman/Ningbo | hrv_lr | T5 full-pool labelled threshold | 21.4 | 94.8 | 57.6 | 38.7 | 53.9 | 0.2 |
| PTB-XL → Chapman/Ningbo | tinycnn | T0 source threshold | – | 97.2 | 43.3 | 32.6 | 65.6 | 2.2 |
| PTB-XL → Chapman/Ningbo | tinycnn | T1 AdaBN | – | 91.6 | 56.8 | 37.4 | 53.8 | 3.4 |
| PTB-XL → Chapman/Ningbo | tinycnn | T2 FRM (EM) | 40.0 | 97.2 | 43.3 | 32.6 | 65.6 | 2.2 |
| PTB-XL → Chapman/Ningbo | tinycnn | T2 FRM (HDy) | 39.5 | 97.2 | 43.5 | 32.6 | 65.4 | 2.2 |
| PTB-XL → Chapman/Ningbo | tinycnn | T2 FRM (BBSE) | 40.0 | 97.2 | 43.3 | 32.6 | 65.6 | 2.2 |
| PTB-XL → Chapman/Ningbo | tinycnn | T2 FRM (oracle π; ablation) | 21.4 | 93.4 | 55.5 | 37.1 | 55.3 | 1.6 |
| PTB-XL → Chapman/Ningbo | tinycnn | T3 AdaBN + FRM (EM) | 23.0 | 94.1 | 54.1 | 36.6 | 56.5 | 0.9 |
| PTB-XL → Chapman/Ningbo | tinycnn | T3 AdaBN + FRM (HDy) | 27.4 | 95.2 | 51.3 | 35.5 | 58.9 | 0.2 |
| PTB-XL → Chapman/Ningbo | tinycnn | T5 full-pool labelled threshold | 21.4 | 96.1 | 50.5 | 35.4 | 59.7 | 1.1 |
| PTB-XL → Chapman/Ningbo | inception | T0 source threshold | – | 93.5 | 62.7 | 41.4 | 49.7 | 1.5 |
| PTB-XL → Chapman/Ningbo | inception | T1 AdaBN | – | 91.9 | 65.2 | 42.7 | 47.3 | 3.1 |
| PTB-XL → Chapman/Ningbo | inception | T2 FRM (EM) | 17.5 | 90.7 | 68.0 | 44.4 | 44.9 | 4.3 |
| PTB-XL → Chapman/Ningbo | inception | T2 FRM (HDy) | 22.2 | 92.5 | 64.4 | 42.2 | 48.1 | 2.5 |
| PTB-XL → Chapman/Ningbo | inception | T2 FRM (BBSE) | 24.9 | 93.5 | 62.7 | 41.4 | 49.7 | 1.5 |
| PTB-XL → Chapman/Ningbo | inception | T2 FRM (oracle π; ablation) | 21.4 | 92.4 | 65.0 | 42.7 | 47.6 | 2.6 |
| PTB-XL → Chapman/Ningbo | inception | T3 AdaBN + FRM (EM) | 13.8 | 89.4 | 69.7 | 45.4 | 43.3 | 5.6 |
| PTB-XL → Chapman/Ningbo | inception | T3 AdaBN + FRM (HDy) | 19.5 | 91.4 | 65.8 | 42.9 | 46.8 | 3.6 |
| PTB-XL → Chapman/Ningbo | inception | T5 full-pool labelled threshold | 21.4 | 94.8 | 59.9 | 40.0 | 52.1 | 0.2 |
| Chapman/Ningbo → PTB-XL | resnet1d | T0 source threshold | – | 91.1 | 76.4 | 23.8 | 28.6 | 3.9 |
| Chapman/Ningbo → PTB-XL | resnet1d | T1 AdaBN | – | 92.4 | 71.3 | 20.6 | 33.5 | 2.6 |
| Chapman/Ningbo → PTB-XL | resnet1d | T2 FRM (EM) | 8.7 | 86.0 | 84.5 | 31.0 | 20.8 | 9.0 |
| Chapman/Ningbo → PTB-XL | resnet1d | T2 FRM (HDy) | 16.1 | 91.1 | 78.8 | 25.8 | 26.5 | 3.9 |
| Chapman/Ningbo → PTB-XL | resnet1d | T2 FRM (BBSE) | 19.1 | 91.1 | 76.4 | 23.8 | 28.6 | 3.9 |
| Chapman/Ningbo → PTB-XL | resnet1d | T2 FRM (oracle π; ablation) | 7.4 | 83.4 | 85.7 | 32.0 | 19.5 | 11.6 |
| Chapman/Ningbo → PTB-XL | resnet1d | T3 AdaBN + FRM (EM) | 14.3 | 89.8 | 80.3 | 26.9 | 25.0 | 5.2 |
| Chapman/Ningbo → PTB-XL | resnet1d | T3 AdaBN + FRM (HDy) | 21.7 | 92.4 | 73.7 | 22.1 | 31.2 | 2.6 |
| Chapman/Ningbo → PTB-XL | resnet1d | T5 full-pool labelled threshold | 7.4 | 94.3 | 69.2 | 19.9 | 35.5 | 0.7 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | T0 source threshold | – | 96.8 | 78.9 | 27.0 | 26.8 | 1.8 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | T2 FRM (EM) | 8.4 | 96.8 | 80.3 | 28.5 | 25.5 | 1.8 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | T2 FRM (HDy) | 8.3 | 96.8 | 80.4 | 28.5 | 25.4 | 1.8 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | T2 FRM (BBSE) | 10.1 | 96.8 | 78.9 | 27.0 | 26.8 | 1.8 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | T2 FRM (oracle π; ablation) | 7.4 | 95.5 | 81.8 | 29.8 | 24.0 | 0.5 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | T5 full-pool labelled threshold | 7.4 | 94.3 | 85.6 | 34.7 | 20.4 | 0.7 |
| Chapman/Ningbo → PTB-XL | hrv_lr | T0 source threshold | – | 97.5 | 43.2 | 12.2 | 59.8 | 2.5 |
| Chapman/Ningbo → PTB-XL | hrv_lr | T2 FRM (EM) | 6.2 | 97.5 | 44.4 | 12.4 | 58.8 | 2.5 |
| Chapman/Ningbo → PTB-XL | hrv_lr | T2 FRM (HDy) | 7.3 | 97.5 | 43.9 | 12.3 | 59.2 | 2.5 |
| Chapman/Ningbo → PTB-XL | hrv_lr | T2 FRM (BBSE) | 8.3 | 97.5 | 43.3 | 12.2 | 59.8 | 2.5 |
| Chapman/Ningbo → PTB-XL | hrv_lr | T2 FRM (oracle π; ablation) | 7.4 | 97.5 | 43.9 | 12.3 | 59.2 | 2.5 |
| Chapman/Ningbo → PTB-XL | hrv_lr | T5 full-pool labelled threshold | 7.4 | 92.4 | 88.0 | 38.5 | 18.0 | 2.6 |
| Chapman/Ningbo → PTB-XL | tinycnn | T0 source threshold | – | 94.3 | 56.1 | 14.8 | 47.7 | 0.7 |
| Chapman/Ningbo → PTB-XL | tinycnn | T1 AdaBN | – | 87.3 | 72.3 | 20.3 | 32.2 | 7.7 |
| Chapman/Ningbo → PTB-XL | tinycnn | T2 FRM (EM) | 32.8 | 91.7 | 58.7 | 15.2 | 45.1 | 3.3 |
| Chapman/Ningbo → PTB-XL | tinycnn | T2 FRM (HDy) | 33.3 | 91.7 | 58.3 | 15.1 | 45.5 | 3.3 |
| Chapman/Ningbo → PTB-XL | tinycnn | T2 FRM (BBSE) | 36.7 | 94.3 | 56.0 | 14.8 | 47.8 | 0.7 |
| Chapman/Ningbo → PTB-XL | tinycnn | T2 FRM (oracle π; ablation) | 7.4 | 83.4 | 78.4 | 23.8 | 26.3 | 11.6 |
| Chapman/Ningbo → PTB-XL | tinycnn | T3 AdaBN + FRM (EM) | 10.5 | 83.4 | 76.2 | 22.1 | 28.3 | 11.6 |
| Chapman/Ningbo → PTB-XL | tinycnn | T3 AdaBN + FRM (HDy) | 9.9 | 83.4 | 76.6 | 22.4 | 27.9 | 11.6 |
| Chapman/Ningbo → PTB-XL | tinycnn | T5 full-pool labelled threshold | 7.4 | 96.8 | 49.1 | 13.3 | 54.3 | 1.8 |
| Chapman/Ningbo → PTB-XL | inception | T0 source threshold | – | 96.2 | 62.8 | 17.3 | 41.7 | 1.2 |
| Chapman/Ningbo → PTB-XL | inception | T1 AdaBN | – | 94.3 | 66.8 | 18.7 | 37.8 | 0.7 |
| Chapman/Ningbo → PTB-XL | inception | T2 FRM (EM) | 15.8 | 93.6 | 71.7 | 21.1 | 33.2 | 1.4 |
| Chapman/Ningbo → PTB-XL | inception | T2 FRM (HDy) | 23.0 | 95.5 | 65.3 | 18.2 | 39.3 | 0.5 |
| Chapman/Ningbo → PTB-XL | inception | T2 FRM (BBSE) | 25.3 | 96.2 | 62.8 | 17.3 | 41.7 | 1.2 |
| Chapman/Ningbo → PTB-XL | inception | T2 FRM (oracle π; ablation) | 7.4 | 90.4 | 78.5 | 25.4 | 26.6 | 4.6 |
| Chapman/Ningbo → PTB-XL | inception | T3 AdaBN + FRM (EM) | 10.7 | 91.7 | 75.5 | 23.2 | 29.6 | 3.3 |
| Chapman/Ningbo → PTB-XL | inception | T3 AdaBN + FRM (HDy) | 17.6 | 93.6 | 70.6 | 20.5 | 34.2 | 1.4 |
| Chapman/Ningbo → PTB-XL | inception | T5 full-pool labelled threshold | 7.4 | 95.5 | 63.8 | 17.6 | 40.7 | 0.5 |
