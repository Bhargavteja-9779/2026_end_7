| Direction | Model | n seeds | AUROC source-val | AUROC target | AUPRC target | AUROC target AdaBN | ECE target |
|---|---|---|---|---|---|---|---|
| PTB-XL → PTB-XL (internal) | hrv_hgb | 3 | 0.975 ± 0.001 | 0.973 ± 0.001 | 0.799 ± 0.006 | – | 0.008 ± 0.002 |
| PTB-XL → PTB-XL (internal) | hrv_lr | 3 | 0.961 ± 0.000 | 0.950 ± 0.000 | 0.733 ± 0.000 | – | 0.011 ± 0.000 |
| PTB-XL → PTB-XL (internal) | resnet1d | 3 | 0.994 ± 0.001 | 0.979 ± 0.002 | 0.912 ± 0.005 | – | 0.009 ± 0.001 |
| PTB-XL → Chapman/Ningbo | hrv_hgb | 3 | 0.975 ± 0.001 | 0.951 ± 0.001 | 0.856 ± 0.004 | – | 0.035 ± 0.002 |
| PTB-XL → Chapman/Ningbo | hrv_lr | 3 | 0.961 ± 0.000 | 0.928 ± 0.000 | 0.812 ± 0.000 | – | 0.049 ± 0.000 |
| PTB-XL → Chapman/Ningbo | inception | 3 | 0.991 ± 0.002 | 0.978 ± 0.004 | 0.919 ± 0.009 | 0.975 ± 0.005 | 0.015 ± 0.001 |
| PTB-XL → Chapman/Ningbo | resnet1d | 5 | 0.993 ± 0.002 | 0.983 ± 0.004 | 0.948 ± 0.008 | 0.980 ± 0.005 | 0.021 ± 0.006 |
| PTB-XL → Chapman/Ningbo | resnet1d_af | 3 | 0.994 ± 0.001 | 0.994 ± 0.003 | 0.888 ± 0.083 | 0.994 ± 0.003 | 0.044 ± 0.009 |
| PTB-XL → Chapman/Ningbo | resnet1d_frac25 | 3 | 0.989 ± 0.002 | 0.961 ± 0.006 | 0.809 ± 0.030 | 0.959 ± 0.005 | 0.024 ± 0.005 |
| PTB-XL → Chapman/Ningbo | resnet1d_frac50 | 3 | 0.992 ± 0.001 | 0.972 ± 0.004 | 0.876 ± 0.050 | 0.970 ± 0.005 | 0.026 ± 0.003 |
| PTB-XL → Chapman/Ningbo | resnet1d_nonorm | 3 | 0.992 ± 0.002 | 0.982 ± 0.003 | 0.950 ± 0.006 | 0.980 ± 0.004 | 0.016 ± 0.003 |
| PTB-XL → Chapman/Ningbo | resnet1d_noprec | 3 | 0.994 ± 0.001 | 0.984 ± 0.005 | 0.957 ± 0.009 | 0.982 ± 0.006 | 0.015 ± 0.003 |
| PTB-XL → Chapman/Ningbo | tinycnn | 3 | 0.994 ± 0.000 | 0.981 ± 0.001 | 0.933 ± 0.004 | 0.978 ± 0.001 | 0.018 ± 0.001 |
| Chapman/Ningbo → PTB-XL | hrv_hgb | 3 | 0.967 ± 0.000 | 0.965 ± 0.001 | 0.722 ± 0.009 | – | 0.051 ± 0.001 |
| Chapman/Ningbo → PTB-XL | hrv_lr | 3 | 0.926 ± 0.000 | 0.948 ± 0.000 | 0.689 ± 0.000 | – | 0.055 ± 0.000 |
| Chapman/Ningbo → PTB-XL | inception | 3 | 0.997 ± 0.000 | 0.968 ± 0.003 | 0.860 ± 0.013 | 0.969 ± 0.003 | 0.029 ± 0.002 |
| Chapman/Ningbo → PTB-XL | resnet1d | 5 | 0.999 ± 0.000 | 0.967 ± 0.001 | 0.870 ± 0.013 | 0.966 ± 0.001 | 0.016 ± 0.003 |
| Chapman/Ningbo → PTB-XL | resnet1d_af | 3 | 0.999 ± 0.000 | 0.974 ± 0.005 | 0.892 ± 0.019 | 0.974 ± 0.006 | 0.015 ± 0.003 |
| Chapman/Ningbo → PTB-XL | resnet1d_frac25 | 3 | 0.996 ± 0.001 | 0.970 ± 0.004 | 0.839 ± 0.033 | 0.969 ± 0.005 | 0.026 ± 0.003 |
| Chapman/Ningbo → PTB-XL | resnet1d_frac50 | 3 | 0.998 ± 0.000 | 0.970 ± 0.008 | 0.877 ± 0.029 | 0.969 ± 0.009 | 0.020 ± 0.005 |
| Chapman/Ningbo → PTB-XL | resnet1d_nonorm | 3 | 0.999 ± 0.000 | 0.970 ± 0.002 | 0.878 ± 0.003 | 0.970 ± 0.002 | 0.015 ± 0.001 |
| Chapman/Ningbo → PTB-XL | resnet1d_noprec | 3 | 0.999 ± 0.000 | 0.968 ± 0.003 | 0.882 ± 0.009 | 0.966 ± 0.003 | 0.015 ± 0.000 |
| Chapman/Ningbo → PTB-XL | tinycnn | 3 | 0.998 ± 0.000 | 0.973 ± 0.001 | 0.893 ± 0.009 | 0.973 ± 0.002 | 0.031 ± 0.019 |
| Chapman/Ningbo (internal) | hrv_hgb | 3 | 0.967 ± 0.000 | 0.968 ± 0.000 | 0.897 ± 0.001 | – | 0.008 ± 0.001 |
| Chapman/Ningbo (internal) | hrv_lr | 3 | 0.926 ± 0.000 | 0.927 ± 0.000 | 0.834 ± 0.000 | – | 0.020 ± 0.000 |
| Chapman/Ningbo (internal) | resnet1d | 3 | 0.999 ± 0.000 | 0.998 ± 0.000 | 0.993 ± 0.000 | – | 0.005 ± 0.001 |
