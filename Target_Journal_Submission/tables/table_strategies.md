| Direction | Model | Strategy | π̂ (%) | Sens (%) | Spec (%) | PPV (%) | Flag rate (%) | |Sens−0.95| (pp) |
|---|---|---|---|---|---|---|---|---|
| PTB-XL → Chapman/Ningbo | resnet1d | T0 source threshold | – | 96.4 ± 1.3 | 91.5 ± 0.6 | 75.4 ± 1.5 | 27.2 ± 0.5 | 1.6 ± 0.8 |
| PTB-XL → Chapman/Ningbo | resnet1d | T1 AdaBN | – | 93.6 ± 2.2 | 93.9 ± 0.7 | 80.7 ± 1.7 | 24.7 ± 1.0 | 1.9 ± 1.7 |
| PTB-XL → Chapman/Ningbo | resnet1d | T2 FRM (EM) | 27.8 ± 1.4 | 96.5 ± 1.8 | 91.1 ± 1.1 | 74.7 ± 2.1 | 27.5 ± 1.2 | 2.0 ± 1.0 |
| PTB-XL → Chapman/Ningbo | resnet1d | T2 FRM (HDy) | 24.4 ± 0.5 | 93.9 ± 0.9 | 94.3 ± 0.6 | 81.6 ± 1.6 | 24.5 ± 0.5 | 1.3 ± 0.7 |
| PTB-XL → Chapman/Ningbo | resnet1d | T2 FRM (BBSE) | 27.5 ± 0.4 | 96.4 ± 1.3 | 91.5 ± 0.6 | 75.4 ± 1.5 | 27.2 ± 0.5 | 1.6 ± 0.8 |
| PTB-XL → Chapman/Ningbo | resnet1d | T2 FRM (oracle π; ablation) | 21.9 ± 0.0 | 89.6 ± 0.9 | 96.2 ± 0.4 | 86.3 ± 1.0 | 22.1 ± 0.4 | 5.4 ± 0.9 |
| PTB-XL → Chapman/Ningbo | resnet1d | T3 AdaBN + FRM (EM) | 23.4 ± 1.6 | 91.8 ± 3.7 | 94.8 ± 0.9 | 82.7 ± 2.0 | 23.6 ± 1.5 | 3.3 ± 3.7 |
| PTB-XL → Chapman/Ningbo | resnet1d | T3 AdaBN + FRM (HDy) | 18.5 ± 1.4 | 80.3 ± 3.6 | 97.4 ± 0.7 | 89.5 ± 2.2 | 19.1 ± 1.3 | 14.7 ± 3.6 |
| PTB-XL → Chapman/Ningbo | resnet1d | T5 full-pool labelled threshold | 21.9 ± 0.0 | 94.8 ± 0.5 | 93.2 ± 1.1 | 79.2 ± 2.6 | 25.5 ± 0.7 | 0.4 ± 0.3 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | T0 source threshold | – | 91.6 ± 0.6 | 86.5 ± 1.0 | 64.8 ± 1.5 | 30.1 ± 0.9 | 3.4 ± 0.6 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | T2 FRM (EM) | 26.1 ± 0.4 | 91.7 ± 0.5 | 86.7 ± 0.8 | 65.0 ± 1.2 | 30.0 ± 0.7 | 3.3 ± 0.5 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | T2 FRM (HDy) | 24.6 ± 0.6 | 91.1 ± 0.7 | 88.1 ± 0.6 | 67.3 ± 1.0 | 28.8 ± 0.6 | 3.9 ± 0.7 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | T2 FRM (BBSE) | 26.3 ± 0.3 | 91.6 ± 0.6 | 86.5 ± 1.0 | 64.8 ± 1.5 | 30.1 ± 0.9 | 3.4 ± 0.6 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | T2 FRM (oracle π; ablation) | 21.9 ± 0.0 | 89.1 ± 1.4 | 89.9 ± 0.7 | 70.5 ± 1.1 | 26.9 ± 0.8 | 5.9 ± 1.4 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | T5 full-pool labelled threshold | 21.9 ± 0.0 | 95.1 ± 0.2 | 76.9 ± 0.2 | 52.7 ± 0.2 | 38.4 ± 0.2 | 0.2 ± 0.1 |
| PTB-XL → Chapman/Ningbo | hrv_lr | T0 source threshold | – | 91.0 ± 0.0 | 84.9 ± 0.0 | 62.0 ± 0.0 | 31.2 ± 0.0 | 4.0 ± 0.0 |
| PTB-XL → Chapman/Ningbo | hrv_lr | T2 FRM (EM) | 25.9 ± 0.0 | 91.6 ± 0.0 | 83.2 ± 0.0 | 59.5 ± 0.0 | 32.7 ± 0.0 | 3.4 ± 0.0 |
| PTB-XL → Chapman/Ningbo | hrv_lr | T2 FRM (HDy) | 23.0 ± 0.0 | 90.7 ± 0.0 | 85.8 ± 0.0 | 63.3 ± 0.0 | 30.5 ± 0.0 | 4.3 ± 0.0 |
| PTB-XL → Chapman/Ningbo | hrv_lr | T2 FRM (BBSE) | 23.9 ± 0.0 | 91.0 ± 0.0 | 84.9 ± 0.0 | 62.0 ± 0.0 | 31.2 ± 0.0 | 4.0 ± 0.0 |
| PTB-XL → Chapman/Ningbo | hrv_lr | T2 FRM (oracle π; ablation) | 21.9 ± 0.0 | 90.0 ± 0.0 | 86.8 ± 0.0 | 64.7 ± 0.0 | 29.6 ± 0.0 | 5.0 ± 0.0 |
| PTB-XL → Chapman/Ningbo | hrv_lr | T5 full-pool labelled threshold | 21.9 ± 0.0 | 95.0 ± 0.0 | 58.2 ± 0.0 | 38.0 ± 0.0 | 53.1 ± 0.0 | 0.0 ± 0.0 |
| PTB-XL → Chapman/Ningbo | tinycnn | T0 source threshold | – | 93.4 ± 0.3 | 93.4 ± 0.1 | 79.2 ± 0.3 | 25.1 ± 0.2 | 1.6 ± 0.3 |
| PTB-XL → Chapman/Ningbo | tinycnn | T1 AdaBN | – | 87.9 ± 0.8 | 95.6 ± 0.3 | 84.4 ± 0.8 | 22.1 ± 0.4 | 7.1 ± 0.8 |
| PTB-XL → Chapman/Ningbo | tinycnn | T2 FRM (EM) | 26.2 ± 0.4 | 94.2 ± 0.6 | 92.8 ± 0.4 | 78.1 ± 0.9 | 25.6 ± 0.4 | 0.8 ± 0.6 |
| PTB-XL → Chapman/Ningbo | tinycnn | T2 FRM (HDy) | 23.5 ± 0.4 | 91.0 ± 0.2 | 95.1 ± 0.1 | 83.3 ± 0.4 | 23.2 ± 0.1 | 4.0 ± 0.2 |
| PTB-XL → Chapman/Ningbo | tinycnn | T2 FRM (BBSE) | 25.6 ± 0.4 | 93.4 ± 0.3 | 93.4 ± 0.1 | 79.2 ± 0.3 | 25.1 ± 0.2 | 1.6 ± 0.3 |
| PTB-XL → Chapman/Ningbo | tinycnn | T2 FRM (oracle π; ablation) | 21.9 ± 0.0 | 87.9 ± 0.7 | 96.2 ± 0.2 | 86.2 ± 0.6 | 21.7 ± 0.2 | 7.1 ± 0.7 |
| PTB-XL → Chapman/Ningbo | tinycnn | T3 AdaBN + FRM (EM) | 21.4 ± 0.1 | 85.8 ± 0.9 | 96.1 ± 0.1 | 85.7 ± 0.4 | 21.3 ± 0.2 | 9.2 ± 0.9 |
| PTB-XL → Chapman/Ningbo | tinycnn | T3 AdaBN + FRM (HDy) | 15.6 ± 0.8 | 70.1 ± 2.9 | 98.2 ± 0.3 | 91.3 ± 1.2 | 16.3 ± 0.9 | 24.9 ± 2.9 |
| PTB-XL → Chapman/Ningbo | tinycnn | T5 full-pool labelled threshold | 21.9 ± 0.0 | 94.5 ± 0.5 | 92.4 ± 0.4 | 77.1 ± 0.9 | 26.1 ± 0.4 | 0.5 ± 0.5 |
| PTB-XL → Chapman/Ningbo | inception | T0 source threshold | – | 95.1 ± 2.0 | 91.0 ± 2.0 | 74.2 ± 4.1 | 27.3 ± 2.0 | 1.5 ± 0.7 |
| PTB-XL → Chapman/Ningbo | inception | T1 AdaBN | – | 90.5 ± 4.5 | 93.9 ± 1.4 | 80.2 ± 3.0 | 24.0 ± 2.0 | 4.5 ± 4.5 |
| PTB-XL → Chapman/Ningbo | inception | T2 FRM (EM) | 27.0 ± 0.8 | 95.7 ± 0.5 | 90.3 ± 0.6 | 72.8 ± 1.2 | 27.9 ± 0.5 | 0.7 ± 0.5 |
| PTB-XL → Chapman/Ningbo | inception | T2 FRM (HDy) | 23.2 ± 0.6 | 91.8 ± 1.5 | 94.0 ± 0.4 | 80.6 ± 0.9 | 24.2 ± 0.6 | 3.2 ± 1.5 |
| PTB-XL → Chapman/Ningbo | inception | T2 FRM (BBSE) | 26.6 ± 1.0 | 95.1 ± 1.9 | 91.0 ± 2.0 | 74.2 ± 4.1 | 27.3 ± 2.0 | 1.5 ± 0.6 |
| PTB-XL → Chapman/Ningbo | inception | T2 FRM (oracle π; ablation) | 21.9 ± 0.0 | 89.6 ± 3.3 | 94.9 ± 0.8 | 82.7 ± 1.7 | 23.1 ± 1.3 | 5.4 ± 3.3 |
| PTB-XL → Chapman/Ningbo | inception | T3 AdaBN + FRM (EM) | 21.8 ± 1.0 | 88.4 ± 1.7 | 95.0 ± 0.4 | 82.7 ± 0.8 | 22.7 ± 0.6 | 6.6 ± 1.7 |
| PTB-XL → Chapman/Ningbo | inception | T3 AdaBN + FRM (HDy) | 16.1 ± 1.5 | 74.7 ± 4.9 | 97.5 ± 0.4 | 88.8 ± 1.3 | 17.9 ± 1.2 | 20.3 ± 4.9 |
| PTB-XL → Chapman/Ningbo | inception | T5 full-pool labelled threshold | 21.9 ± 0.0 | 94.9 ± 0.3 | 91.2 ± 0.9 | 74.5 ± 2.0 | 27.1 ± 0.8 | 0.2 ± 0.1 |
| Chapman/Ningbo → PTB-XL | resnet1d | T0 source threshold | – | 85.7 ± 1.2 | 99.0 ± 0.1 | 87.0 ± 1.4 | 7.4 ± 0.2 | 9.3 ± 1.2 |
| Chapman/Ningbo → PTB-XL | resnet1d | T1 AdaBN | – | 88.7 ± 0.8 | 98.1 ± 0.2 | 79.5 ± 1.6 | 8.4 ± 0.2 | 6.3 ± 0.8 |
| Chapman/Ningbo → PTB-XL | resnet1d | T2 FRM (EM) | 7.8 ± 0.2 | 85.5 ± 1.6 | 99.0 ± 0.2 | 87.1 ± 1.8 | 7.3 ± 0.3 | 9.5 ± 1.6 |
| Chapman/Ningbo → PTB-XL | resnet1d | T2 FRM (HDy) | 7.6 ± 0.2 | 83.9 ± 1.9 | 99.1 ± 0.1 | 88.5 ± 1.3 | 7.1 ± 0.3 | 11.1 ± 1.9 |
| Chapman/Ningbo → PTB-XL | resnet1d | T2 FRM (BBSE) | 7.8 ± 0.1 | 85.9 ± 1.5 | 98.9 ± 0.1 | 86.8 ± 1.3 | 7.4 ± 0.2 | 9.1 ± 1.5 |
| Chapman/Ningbo → PTB-XL | resnet1d | T2 FRM (oracle π; ablation) | 7.4 ± 0.0 | 82.4 ± 2.5 | 99.3 ± 0.2 | 90.2 ± 1.7 | 6.8 ± 0.3 | 12.6 ± 2.5 |
| Chapman/Ningbo → PTB-XL | resnet1d | T3 AdaBN + FRM (EM) | 9.2 ± 0.3 | 89.4 ± 0.7 | 97.7 ± 0.6 | 75.8 ± 4.3 | 8.9 ± 0.6 | 5.6 ± 0.7 |
| Chapman/Ningbo → PTB-XL | resnet1d | T3 AdaBN + FRM (HDy) | 9.0 ± 0.2 | 88.9 ± 0.7 | 98.0 ± 0.3 | 78.4 ± 2.6 | 8.5 ± 0.4 | 6.1 ± 0.7 |
| Chapman/Ningbo → PTB-XL | resnet1d | T5 full-pool labelled threshold | 7.4 ± 0.0 | 88.8 ± 0.9 | 98.1 ± 0.3 | 79.6 ± 2.8 | 8.4 ± 0.4 | 6.2 ± 0.9 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | T0 source threshold | – | 96.8 ± 0.0 | 80.6 ± 0.7 | 28.8 ± 0.8 | 25.2 ± 0.7 | 1.8 ± 0.0 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | T2 FRM (EM) | 7.4 ± 0.1 | 96.6 ± 0.4 | 83.3 ± 0.5 | 31.9 ± 0.8 | 22.7 ± 0.5 | 1.6 ± 0.4 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | T2 FRM (HDy) | 7.8 ± 0.1 | 96.6 ± 0.4 | 83.0 ± 0.5 | 31.6 ± 0.7 | 22.9 ± 0.5 | 1.6 ± 0.4 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | T2 FRM (BBSE) | 10.7 ± 0.7 | 96.8 ± 0.0 | 80.6 ± 0.7 | 28.8 ± 0.8 | 25.2 ± 0.7 | 1.8 ± 0.0 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | T2 FRM (oracle π; ablation) | 7.4 ± 0.0 | 96.6 ± 0.4 | 83.2 ± 0.5 | 31.8 ± 0.8 | 22.7 ± 0.5 | 1.6 ± 0.4 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | T5 full-pool labelled threshold | 7.4 ± 0.0 | 91.9 ± 0.7 | 91.3 ± 0.2 | 46.1 ± 0.7 | 14.9 ± 0.1 | 3.1 ± 0.7 |
| Chapman/Ningbo → PTB-XL | hrv_lr | T0 source threshold | – | 97.5 ± 0.0 | 48.3 ± 0.0 | 13.2 ± 0.0 | 55.1 ± 0.0 | 2.5 ± 0.0 |
| Chapman/Ningbo → PTB-XL | hrv_lr | T2 FRM (EM) | 6.1 ± 0.0 | 97.5 ± 0.0 | 48.3 ± 0.0 | 13.2 ± 0.0 | 55.1 ± 0.0 | 2.5 ± 0.0 |
| Chapman/Ningbo → PTB-XL | hrv_lr | T2 FRM (HDy) | 7.2 ± 0.0 | 97.5 ± 0.0 | 48.0 ± 0.0 | 13.2 ± 0.0 | 55.4 ± 0.0 | 2.5 ± 0.0 |
| Chapman/Ningbo → PTB-XL | hrv_lr | T2 FRM (BBSE) | 6.5 ± 0.0 | 97.5 ± 0.0 | 48.2 ± 0.0 | 13.2 ± 0.0 | 55.2 ± 0.0 | 2.5 ± 0.0 |
| Chapman/Ningbo → PTB-XL | hrv_lr | T2 FRM (oracle π; ablation) | 7.4 ± 0.0 | 97.5 ± 0.0 | 47.9 ± 0.0 | 13.1 ± 0.0 | 55.5 ± 0.0 | 2.5 ± 0.0 |
| Chapman/Ningbo → PTB-XL | hrv_lr | T5 full-pool labelled threshold | 7.4 ± 0.0 | 92.4 ± 0.0 | 88.2 ± 0.0 | 38.8 ± 0.0 | 17.8 ± 0.0 | 2.6 ± 0.0 |
| Chapman/Ningbo → PTB-XL | tinycnn | T0 source threshold | – | 87.0 ± 0.4 | 98.3 ± 0.2 | 80.9 ± 1.5 | 8.1 ± 0.1 | 8.0 ± 0.4 |
| Chapman/Ningbo → PTB-XL | tinycnn | T1 AdaBN | – | 89.2 ± 2.8 | 97.5 ± 1.0 | 74.9 ± 7.4 | 9.0 ± 1.1 | 5.8 ± 2.8 |
| Chapman/Ningbo → PTB-XL | tinycnn | T2 FRM (EM) | 8.7 ± 2.1 | 87.5 ± 2.9 | 97.6 ± 1.8 | 76.1 ± 12.2 | 8.8 ± 1.8 | 7.5 ± 2.9 |
| Chapman/Ningbo → PTB-XL | tinycnn | T2 FRM (HDy) | 7.6 ± 0.3 | 86.2 ± 1.3 | 98.5 ± 0.3 | 82.4 ± 2.4 | 7.8 ± 0.3 | 8.8 ± 1.3 |
| Chapman/Ningbo → PTB-XL | tinycnn | T2 FRM (BBSE) | 7.7 ± 0.1 | 87.3 ± 0.0 | 98.3 ± 0.2 | 80.9 ± 1.5 | 8.1 ± 0.1 | 7.7 ± 0.0 |
| Chapman/Ningbo → PTB-XL | tinycnn | T2 FRM (oracle π; ablation) | 7.4 ± 0.0 | 86.0 ± 1.1 | 98.6 ± 0.1 | 83.5 ± 0.5 | 7.7 ± 0.1 | 9.0 ± 1.1 |
| Chapman/Ningbo → PTB-XL | tinycnn | T3 AdaBN + FRM (EM) | 9.9 ± 0.2 | 91.1 ± 0.6 | 96.5 ± 0.4 | 68.2 ± 2.9 | 10.0 ± 0.4 | 3.9 ± 0.6 |
| Chapman/Ningbo → PTB-XL | tinycnn | T3 AdaBN + FRM (HDy) | 8.8 ± 1.3 | 89.4 ± 2.9 | 97.4 ± 1.0 | 74.1 ± 7.3 | 9.1 ± 1.1 | 5.6 ± 2.9 |
| Chapman/Ningbo → PTB-XL | tinycnn | T5 full-pool labelled threshold | 7.4 ± 0.0 | 90.9 ± 1.6 | 96.5 ± 0.8 | 68.1 ± 4.7 | 10.0 ± 0.9 | 4.1 ± 1.6 |
| Chapman/Ningbo → PTB-XL | inception | T0 source threshold | – | 87.0 ± 2.7 | 97.0 ± 0.2 | 70.0 ± 0.9 | 9.3 ± 0.4 | 8.0 ± 2.7 |
| Chapman/Ningbo → PTB-XL | inception | T1 AdaBN | – | 89.6 ± 1.9 | 95.7 ± 0.4 | 62.6 ± 2.1 | 10.7 ± 0.5 | 5.4 ± 1.9 |
| Chapman/Ningbo → PTB-XL | inception | T2 FRM (EM) | 8.3 ± 0.3 | 87.3 ± 2.3 | 96.8 ± 0.0 | 68.8 ± 0.6 | 9.5 ± 0.2 | 7.7 ± 2.3 |
| Chapman/Ningbo → PTB-XL | inception | T2 FRM (HDy) | 7.9 ± 0.1 | 86.8 ± 2.4 | 97.1 ± 0.2 | 70.5 ± 0.6 | 9.2 ± 0.3 | 8.2 ± 2.4 |
| Chapman/Ningbo → PTB-XL | inception | T2 FRM (BBSE) | 8.0 ± 0.1 | 87.0 ± 2.7 | 97.0 ± 0.2 | 69.9 ± 1.0 | 9.3 ± 0.4 | 8.0 ± 2.7 |
| Chapman/Ningbo → PTB-XL | inception | T2 FRM (oracle π; ablation) | 7.4 ± 0.0 | 86.2 ± 1.8 | 97.7 ± 0.1 | 74.9 ± 0.8 | 8.6 ± 0.2 | 8.8 ± 1.8 |
| Chapman/Ningbo → PTB-XL | inception | T3 AdaBN + FRM (EM) | 10.1 ± 0.2 | 90.2 ± 1.9 | 95.3 ± 0.4 | 60.8 ± 1.7 | 11.1 ± 0.4 | 4.8 ± 1.9 |
| Chapman/Ningbo → PTB-XL | inception | T3 AdaBN + FRM (HDy) | 9.5 ± 0.2 | 89.2 ± 2.5 | 95.8 ± 0.5 | 63.3 ± 2.5 | 10.5 ± 0.6 | 5.8 ± 2.5 |
| Chapman/Ningbo → PTB-XL | inception | T5 full-pool labelled threshold | 7.4 ± 0.0 | 90.2 ± 2.0 | 95.0 ± 1.2 | 59.8 ± 5.1 | 11.4 ± 1.2 | 4.8 ± 2.0 |
