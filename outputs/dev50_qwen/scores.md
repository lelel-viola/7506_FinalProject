# Dev 实验评分

案件 50；条件 28；全组共同有效 50。

| 条件 | 完成率 | 有效n | MAE(月) | ≤3月 | ≤6月 |
| --- | ---: | ---: | ---: | ---: | ---: |
| base__char24__k1__fact_cases | 100.0% | 50 | 3.4600 | 0.7000 | 0.8400 |
| base__char24__k1__fact_law_cases | 100.0% | 50 | 3.3600 | 0.7200 | 0.8400 |
| base__char24__k2__fact_cases | 100.0% | 50 | 3.5800 | 0.6800 | 0.8400 |
| base__char24__k2__fact_law_cases | 100.0% | 50 | 3.7800 | 0.6400 | 0.8200 |
| base__fact_law | 100.0% | 50 | 4.0200 | 0.6400 | 0.8000 |
| base__fact_only | 100.0% | 50 | 4.1800 | 0.6000 | 0.8200 |
| base__random__k1__fact_cases | 100.0% | 50 | 3.7800 | 0.6400 | 0.8200 |
| base__random__k1__fact_law_cases | 100.0% | 50 | 3.4800 | 0.7000 | 0.8800 |
| base__random__k2__fact_cases | 100.0% | 50 | 3.8600 | 0.6200 | 0.8400 |
| base__random__k2__fact_law_cases | 100.0% | 50 | 3.7800 | 0.6400 | 0.8200 |
| base__stored__k1__fact_cases | 100.0% | 50 | 3.5400 | 0.7200 | 0.8400 |
| base__stored__k1__fact_law_cases | 100.0% | 50 | 3.5800 | 0.7000 | 0.8400 |
| base__stored__k2__fact_cases | 100.0% | 50 | 3.5000 | 0.7200 | 0.8200 |
| base__stored__k2__fact_law_cases | 100.0% | 50 | 3.7400 | 0.6800 | 0.8200 |
| guided__char24__k1__fact_cases | 100.0% | 50 | 3.7800 | 0.6600 | 0.8000 |
| guided__char24__k1__fact_law_cases | 100.0% | 50 | 3.6600 | 0.6400 | 0.8000 |
| guided__char24__k2__fact_cases | 100.0% | 50 | 3.6600 | 0.6400 | 0.8400 |
| guided__char24__k2__fact_law_cases | 100.0% | 50 | 3.8200 | 0.6400 | 0.7800 |
| guided__fact_law | 100.0% | 50 | 3.9000 | 0.6400 | 0.8200 |
| guided__fact_only | 100.0% | 50 | 4.2200 | 0.6400 | 0.8000 |
| guided__random__k1__fact_cases | 100.0% | 50 | 3.6200 | 0.6800 | 0.8200 |
| guided__random__k1__fact_law_cases | 100.0% | 50 | 3.9800 | 0.6400 | 0.8200 |
| guided__random__k2__fact_cases | 100.0% | 50 | 3.5800 | 0.6600 | 0.8400 |
| guided__random__k2__fact_law_cases | 100.0% | 50 | 3.6200 | 0.6600 | 0.8400 |
| guided__stored__k1__fact_cases | 100.0% | 50 | 3.7400 | 0.6800 | 0.8000 |
| guided__stored__k1__fact_law_cases | 100.0% | 50 | 3.7000 | 0.6600 | 0.8000 |
| guided__stored__k2__fact_cases | 100.0% | 50 | 3.5000 | 0.6800 | 0.8400 |
| guided__stored__k2__fact_law_cases | 100.0% | 50 | 3.5400 | 0.7000 | 0.8200 |

## 配对比较

差值为 B−A：MAE 负值有利于 B；命中率正值有利于 B。以下n为该对方法共同有效数。

| 类型 | A | B | n | MAE差值 | 95%区间 |
| --- | --- | --- | ---: | ---: | --- |
| law | base__fact_only | base__fact_law | 50 | -0.1600 | [-0.72, 0.36] |
| add_reference_cases | base__fact_only | base__random__k1__fact_cases | 50 | -0.4000 | [-1.0, 0.12] |
| add_reference_cases | base__fact_only | base__random__k2__fact_cases | 50 | -0.3200 | [-0.96, 0.16] |
| add_reference_cases | base__fact_only | base__stored__k1__fact_cases | 50 | -0.6400 | [-1.4, 0.02] |
| add_reference_cases | base__fact_only | base__stored__k2__fact_cases | 50 | -0.6800 | [-1.48, 0.0] |
| add_reference_cases | base__fact_only | base__char24__k1__fact_cases | 50 | -0.7200 | [-1.42, -0.14] |
| add_reference_cases | base__fact_only | base__char24__k2__fact_cases | 50 | -0.6000 | [-1.44, 0.2] |
| prompt | base__fact_only | guided__fact_only | 50 | 0.0400 | [-0.48, 0.68] |
| add_reference_cases | base__fact_law | base__random__k1__fact_law_cases | 50 | -0.5400 | [-1.34, 0.12] |
| add_reference_cases | base__fact_law | base__random__k2__fact_law_cases | 50 | -0.2400 | [-1.04, 0.44] |
| add_reference_cases | base__fact_law | base__stored__k1__fact_law_cases | 50 | -0.4400 | [-1.2, 0.24] |
| add_reference_cases | base__fact_law | base__stored__k2__fact_law_cases | 50 | -0.2800 | [-1.0, 0.32] |
| add_reference_cases | base__fact_law | base__char24__k1__fact_law_cases | 50 | -0.6600 | [-1.42, 0.04] |
| add_reference_cases | base__fact_law | base__char24__k2__fact_law_cases | 50 | -0.2400 | [-0.88, 0.28] |
| prompt | base__fact_law | guided__fact_law | 50 | -0.1200 | [-0.6, 0.32] |
| law | base__random__k1__fact_cases | base__random__k1__fact_law_cases | 50 | -0.3000 | [-0.72, 0.02] |
| k | base__random__k1__fact_cases | base__random__k2__fact_cases | 50 | 0.0800 | [-0.16, 0.32] |
| method | base__random__k1__fact_cases | base__stored__k1__fact_cases | 50 | -0.2400 | [-0.76, 0.22] |
| method | base__random__k1__fact_cases | base__char24__k1__fact_cases | 50 | -0.3200 | [-0.82, 0.16] |
| prompt | base__random__k1__fact_cases | guided__random__k1__fact_cases | 50 | -0.1600 | [-0.44, 0.08] |
| k | base__random__k1__fact_law_cases | base__random__k2__fact_law_cases | 50 | 0.3000 | [-0.02, 0.7] |
| method | base__random__k1__fact_law_cases | base__stored__k1__fact_law_cases | 50 | 0.1000 | [-0.36, 0.56] |
| method | base__random__k1__fact_law_cases | base__char24__k1__fact_law_cases | 50 | -0.1200 | [-0.6, 0.38] |
| prompt | base__random__k1__fact_law_cases | guided__random__k1__fact_law_cases | 50 | 0.5000 | [-0.04, 1.18] |
| law | base__random__k2__fact_cases | base__random__k2__fact_law_cases | 50 | -0.0800 | [-0.4, 0.2] |
| method | base__random__k2__fact_cases | base__stored__k2__fact_cases | 50 | -0.3600 | [-1.04, 0.36] |
| method | base__random__k2__fact_cases | base__char24__k2__fact_cases | 50 | -0.2800 | [-1.04, 0.52] |
| prompt | base__random__k2__fact_cases | guided__random__k2__fact_cases | 50 | -0.2800 | [-0.68, 0.08] |
| method | base__random__k2__fact_law_cases | base__stored__k2__fact_law_cases | 50 | -0.0400 | [-0.48, 0.4] |
| method | base__random__k2__fact_law_cases | base__char24__k2__fact_law_cases | 50 | 0.0000 | [-0.56, 0.6] |
| prompt | base__random__k2__fact_law_cases | guided__random__k2__fact_law_cases | 50 | -0.1600 | [-0.52, 0.12] |
| law | base__stored__k1__fact_cases | base__stored__k1__fact_law_cases | 50 | 0.0400 | [-0.22, 0.3] |
| k | base__stored__k1__fact_cases | base__stored__k2__fact_cases | 50 | -0.0400 | [-0.64, 0.58] |
| method | base__stored__k1__fact_cases | base__char24__k1__fact_cases | 50 | -0.0800 | [-0.4, 0.24] |
| prompt | base__stored__k1__fact_cases | guided__stored__k1__fact_cases | 50 | 0.2000 | [-0.12, 0.56] |
| k | base__stored__k1__fact_law_cases | base__stored__k2__fact_law_cases | 50 | 0.1600 | [-0.2, 0.56] |
| method | base__stored__k1__fact_law_cases | base__char24__k1__fact_law_cases | 50 | -0.2200 | [-0.62, 0.12] |
| prompt | base__stored__k1__fact_law_cases | guided__stored__k1__fact_law_cases | 50 | 0.1200 | [-0.32, 0.56] |
| law | base__stored__k2__fact_cases | base__stored__k2__fact_law_cases | 50 | 0.2400 | [-0.12, 0.64] |
| method | base__stored__k2__fact_cases | base__char24__k2__fact_cases | 50 | 0.0800 | [-0.44, 0.6] |
| prompt | base__stored__k2__fact_cases | guided__stored__k2__fact_cases | 50 | 0.0000 | [-0.32, 0.24] |
| method | base__stored__k2__fact_law_cases | base__char24__k2__fact_law_cases | 50 | 0.0400 | [-0.32, 0.44] |
| prompt | base__stored__k2__fact_law_cases | guided__stored__k2__fact_law_cases | 50 | -0.2000 | [-0.6, 0.12] |
| law | base__char24__k1__fact_cases | base__char24__k1__fact_law_cases | 50 | -0.1000 | [-0.44, 0.22] |
| k | base__char24__k1__fact_cases | base__char24__k2__fact_cases | 50 | 0.1200 | [-0.62, 0.84] |
| prompt | base__char24__k1__fact_cases | guided__char24__k1__fact_cases | 50 | 0.3200 | [-0.1, 0.8] |
| k | base__char24__k1__fact_law_cases | base__char24__k2__fact_law_cases | 50 | 0.4200 | [0.02, 0.9] |
| prompt | base__char24__k1__fact_law_cases | guided__char24__k1__fact_law_cases | 50 | 0.3000 | [-0.2, 0.8] |
| law | base__char24__k2__fact_cases | base__char24__k2__fact_law_cases | 50 | 0.2000 | [-0.2, 0.68] |
| prompt | base__char24__k2__fact_cases | guided__char24__k2__fact_cases | 50 | 0.0800 | [-0.32, 0.52] |
| prompt | base__char24__k2__fact_law_cases | guided__char24__k2__fact_law_cases | 50 | 0.0400 | [-0.36, 0.44] |
| law | guided__fact_only | guided__fact_law | 50 | -0.3200 | [-0.96, 0.12] |
| add_reference_cases | guided__fact_only | guided__random__k1__fact_cases | 50 | -0.6000 | [-1.44, 0.08] |
| add_reference_cases | guided__fact_only | guided__random__k2__fact_cases | 50 | -0.6400 | [-1.64, 0.16] |
| add_reference_cases | guided__fact_only | guided__stored__k1__fact_cases | 50 | -0.4800 | [-1.36, 0.2] |
| add_reference_cases | guided__fact_only | guided__stored__k2__fact_cases | 50 | -0.7200 | [-1.6, 0.04] |
| add_reference_cases | guided__fact_only | guided__char24__k1__fact_cases | 50 | -0.4400 | [-1.32, 0.36] |
| add_reference_cases | guided__fact_only | guided__char24__k2__fact_cases | 50 | -0.5600 | [-1.48, 0.2] |
| add_reference_cases | guided__fact_law | guided__random__k1__fact_law_cases | 50 | 0.0800 | [-0.32, 0.52] |
| add_reference_cases | guided__fact_law | guided__random__k2__fact_law_cases | 50 | -0.2800 | [-1.2, 0.44] |
| add_reference_cases | guided__fact_law | guided__stored__k1__fact_law_cases | 50 | -0.2000 | [-0.84, 0.32] |
| add_reference_cases | guided__fact_law | guided__stored__k2__fact_law_cases | 50 | -0.3600 | [-1.08, 0.24] |
| add_reference_cases | guided__fact_law | guided__char24__k1__fact_law_cases | 50 | -0.2400 | [-0.96, 0.4] |
| add_reference_cases | guided__fact_law | guided__char24__k2__fact_law_cases | 50 | -0.0800 | [-0.92, 0.76] |
| law | guided__random__k1__fact_cases | guided__random__k1__fact_law_cases | 50 | 0.3600 | [-0.04, 0.96] |
| k | guided__random__k1__fact_cases | guided__random__k2__fact_cases | 50 | -0.0400 | [-0.36, 0.2] |
| method | guided__random__k1__fact_cases | guided__stored__k1__fact_cases | 50 | 0.1200 | [-0.24, 0.44] |
| method | guided__random__k1__fact_cases | guided__char24__k1__fact_cases | 50 | 0.1600 | [-0.24, 0.56] |
| k | guided__random__k1__fact_law_cases | guided__random__k2__fact_law_cases | 50 | -0.3600 | [-1.16, 0.12] |
| method | guided__random__k1__fact_law_cases | guided__stored__k1__fact_law_cases | 50 | -0.2800 | [-0.96, 0.24] |
| method | guided__random__k1__fact_law_cases | guided__char24__k1__fact_law_cases | 50 | -0.3200 | [-1.08, 0.32] |
| law | guided__random__k2__fact_cases | guided__random__k2__fact_law_cases | 50 | 0.0400 | [-0.16, 0.24] |
| method | guided__random__k2__fact_cases | guided__stored__k2__fact_cases | 50 | -0.0800 | [-0.68, 0.48] |
| method | guided__random__k2__fact_cases | guided__char24__k2__fact_cases | 50 | 0.0800 | [-0.56, 0.68] |
| method | guided__random__k2__fact_law_cases | guided__stored__k2__fact_law_cases | 50 | -0.0800 | [-0.64, 0.44] |
| method | guided__random__k2__fact_law_cases | guided__char24__k2__fact_law_cases | 50 | 0.2000 | [-0.4, 0.84] |
| law | guided__stored__k1__fact_cases | guided__stored__k1__fact_law_cases | 50 | -0.0400 | [-0.36, 0.2] |
| k | guided__stored__k1__fact_cases | guided__stored__k2__fact_cases | 50 | -0.2400 | [-0.8, 0.28] |
| method | guided__stored__k1__fact_cases | guided__char24__k1__fact_cases | 50 | 0.0400 | [-0.32, 0.44] |
| k | guided__stored__k1__fact_law_cases | guided__stored__k2__fact_law_cases | 50 | -0.1600 | [-0.48, 0.08] |
| method | guided__stored__k1__fact_law_cases | guided__char24__k1__fact_law_cases | 50 | -0.0400 | [-0.4, 0.36] |
| law | guided__stored__k2__fact_cases | guided__stored__k2__fact_law_cases | 50 | 0.0400 | [-0.36, 0.48] |
| method | guided__stored__k2__fact_cases | guided__char24__k2__fact_cases | 50 | 0.1600 | [-0.28, 0.68] |
| method | guided__stored__k2__fact_law_cases | guided__char24__k2__fact_law_cases | 50 | 0.2800 | [-0.2, 0.92] |
| law | guided__char24__k1__fact_cases | guided__char24__k1__fact_law_cases | 50 | -0.1200 | [-0.44, 0.16] |
| k | guided__char24__k1__fact_cases | guided__char24__k2__fact_cases | 50 | -0.1200 | [-0.64, 0.32] |
| k | guided__char24__k1__fact_law_cases | guided__char24__k2__fact_law_cases | 50 | 0.1600 | [-0.36, 0.8] |
| law | guided__char24__k2__fact_cases | guided__char24__k2__fact_law_cases | 50 | 0.1600 | [-0.32, 0.72] |
| model_vs_simple_baseline | pool_median | base__char24__k1__fact_cases | 50 | -1.5600 | [-2.56, -0.62] |
| model_vs_simple_baseline | pool_median | base__char24__k1__fact_law_cases | 50 | -1.6600 | [-2.58, -0.8] |
| model_vs_simple_baseline | pool_median | base__char24__k2__fact_cases | 50 | -1.4400 | [-2.68, -0.28] |
| model_vs_simple_baseline | pool_median | base__char24__k2__fact_law_cases | 50 | -1.2400 | [-2.28, -0.2] |
| model_vs_simple_baseline | pool_median | base__fact_law | 50 | -1.0000 | [-2.2, 0.12] |
| model_vs_simple_baseline | pool_median | base__fact_only | 50 | -0.8400 | [-1.88, 0.12] |
| model_vs_simple_baseline | pool_median | base__random__k1__fact_cases | 50 | -1.2400 | [-2.28, -0.32] |
| model_vs_simple_baseline | pool_median | base__random__k1__fact_law_cases | 50 | -1.5400 | [-2.48, -0.7] |
| model_vs_simple_baseline | pool_median | base__random__k2__fact_cases | 50 | -1.1600 | [-2.12, -0.24] |
| model_vs_simple_baseline | pool_median | base__random__k2__fact_law_cases | 50 | -1.2400 | [-2.24, -0.32] |
| model_vs_simple_baseline | pool_median | base__stored__k1__fact_cases | 50 | -1.4800 | [-2.5, -0.52] |
| model_vs_simple_baseline | pool_median | base__stored__k1__fact_law_cases | 50 | -1.4400 | [-2.44, -0.5590000000000146] |
| model_vs_simple_baseline | pool_median | base__stored__k2__fact_cases | 50 | -1.5200 | [-2.76, -0.36] |
| model_vs_simple_baseline | pool_median | base__stored__k2__fact_law_cases | 50 | -1.2800 | [-2.32, -0.32] |
| model_vs_simple_baseline | pool_median | guided__char24__k1__fact_cases | 50 | -1.2400 | [-2.32, -0.2] |
| model_vs_simple_baseline | pool_median | guided__char24__k1__fact_law_cases | 50 | -1.3600 | [-2.56, -0.32] |
| model_vs_simple_baseline | pool_median | guided__char24__k2__fact_cases | 50 | -1.3600 | [-2.48, -0.35900000000001453] |
| model_vs_simple_baseline | pool_median | guided__char24__k2__fact_law_cases | 50 | -1.2000 | [-2.16, -0.28] |
| model_vs_simple_baseline | pool_median | guided__fact_law | 50 | -1.1200 | [-2.44, 0.0] |
| model_vs_simple_baseline | pool_median | guided__fact_only | 50 | -0.8000 | [-1.92, 0.24] |
| model_vs_simple_baseline | pool_median | guided__random__k1__fact_cases | 50 | -1.4000 | [-2.44, -0.48] |
| model_vs_simple_baseline | pool_median | guided__random__k1__fact_law_cases | 50 | -1.0400 | [-2.12, -0.08] |
| model_vs_simple_baseline | pool_median | guided__random__k2__fact_cases | 50 | -1.4400 | [-2.52, -0.44] |
| model_vs_simple_baseline | pool_median | guided__random__k2__fact_law_cases | 50 | -1.4000 | [-2.44, -0.4] |
| model_vs_simple_baseline | pool_median | guided__stored__k1__fact_cases | 50 | -1.2800 | [-2.32, -0.31900000000001455] |
| model_vs_simple_baseline | pool_median | guided__stored__k1__fact_law_cases | 50 | -1.3200 | [-2.48, -0.32] |
| model_vs_simple_baseline | pool_median | guided__stored__k2__fact_cases | 50 | -1.5200 | [-2.72, -0.4] |
| model_vs_simple_baseline | pool_median | guided__stored__k2__fact_law_cases | 50 | -1.4800 | [-2.64, -0.44] |
| model_vs_simple_baseline | mean__stored__k1 | base__char24__k1__fact_cases | 50 | -3.4600 | [-5.9, -1.36] |
| model_vs_simple_baseline | mean__stored__k1 | base__char24__k1__fact_law_cases | 50 | -3.5600 | [-6.08, -1.4] |
| model_vs_simple_baseline | mean__stored__k1 | base__char24__k2__fact_cases | 50 | -3.3400 | [-5.92, -1.14] |
| model_vs_simple_baseline | mean__stored__k1 | base__char24__k2__fact_law_cases | 50 | -3.1400 | [-5.68, -1.02] |
| model_vs_simple_baseline | mean__stored__k1 | base__fact_law | 50 | -2.9000 | [-5.54, -0.5995000000000072] |
| model_vs_simple_baseline | mean__stored__k1 | base__fact_only | 50 | -2.7400 | [-5.4, -0.6] |
| model_vs_simple_baseline | mean__stored__k1 | base__random__k1__fact_cases | 50 | -3.1400 | [-5.68, -1.02] |
| model_vs_simple_baseline | mean__stored__k1 | base__random__k1__fact_law_cases | 50 | -3.4400 | [-5.9405, -1.36] |
| model_vs_simple_baseline | mean__stored__k1 | base__random__k2__fact_cases | 50 | -3.0600 | [-5.62, -1.0195000000000074] |
| model_vs_simple_baseline | mean__stored__k1 | base__random__k2__fact_law_cases | 50 | -3.1400 | [-5.6205, -1.0795000000000075] |
| model_vs_simple_baseline | mean__stored__k1 | base__stored__k1__fact_cases | 50 | -3.3800 | [-5.94, -1.2595000000000074] |
| model_vs_simple_baseline | mean__stored__k1 | base__stored__k1__fact_law_cases | 50 | -3.3400 | [-5.8, -1.26] |
| model_vs_simple_baseline | mean__stored__k1 | base__stored__k2__fact_cases | 50 | -3.4200 | [-6.04, -1.2195000000000074] |
| model_vs_simple_baseline | mean__stored__k1 | base__stored__k2__fact_law_cases | 50 | -3.1800 | [-5.78, -1.1] |
| model_vs_simple_baseline | mean__stored__k1 | guided__char24__k1__fact_cases | 50 | -3.1400 | [-5.68, -0.94] |
| model_vs_simple_baseline | mean__stored__k1 | guided__char24__k1__fact_law_cases | 50 | -3.2600 | [-5.98, -1.04] |
| model_vs_simple_baseline | mean__stored__k1 | guided__char24__k2__fact_cases | 50 | -3.2600 | [-5.8004999999999995, -1.1195000000000075] |
| model_vs_simple_baseline | mean__stored__k1 | guided__char24__k2__fact_law_cases | 50 | -3.1000 | [-5.66, -1.04] |
| model_vs_simple_baseline | mean__stored__k1 | guided__fact_law | 50 | -3.0200 | [-5.6, -0.76] |
| model_vs_simple_baseline | mean__stored__k1 | guided__fact_only | 50 | -2.7000 | [-5.3, -0.5395000000000073] |
| model_vs_simple_baseline | mean__stored__k1 | guided__random__k1__fact_cases | 50 | -3.3000 | [-5.7405, -1.22] |
| model_vs_simple_baseline | mean__stored__k1 | guided__random__k1__fact_law_cases | 50 | -2.9400 | [-5.62, -0.66] |
| model_vs_simple_baseline | mean__stored__k1 | guided__random__k2__fact_cases | 50 | -3.3400 | [-5.82, -1.32] |
| model_vs_simple_baseline | mean__stored__k1 | guided__random__k2__fact_law_cases | 50 | -3.3000 | [-5.800999999999999, -1.26] |
| model_vs_simple_baseline | mean__stored__k1 | guided__stored__k1__fact_cases | 50 | -3.1800 | [-5.64, -1.0] |
| model_vs_simple_baseline | mean__stored__k1 | guided__stored__k1__fact_law_cases | 50 | -3.2200 | [-5.72, -1.02] |
| model_vs_simple_baseline | mean__stored__k1 | guided__stored__k2__fact_cases | 50 | -3.4200 | [-6.08, -1.24] |
| model_vs_simple_baseline | mean__stored__k1 | guided__stored__k2__fact_law_cases | 50 | -3.3800 | [-5.9205, -1.24] |
| model_vs_simple_baseline | mean__stored__k2 | base__char24__k1__fact_cases | 50 | -2.7400 | [-4.38, -1.24] |
| model_vs_simple_baseline | mean__stored__k2 | base__char24__k1__fact_law_cases | 50 | -2.8400 | [-4.53, -1.4] |
| model_vs_simple_baseline | mean__stored__k2 | base__char24__k2__fact_cases | 50 | -2.6200 | [-4.35, -1.04] |
| model_vs_simple_baseline | mean__stored__k2 | base__char24__k2__fact_law_cases | 50 | -2.4200 | [-4.1, -0.81] |
| model_vs_simple_baseline | mean__stored__k2 | base__fact_law | 50 | -2.1800 | [-3.97, -0.42975000000000363] |
| model_vs_simple_baseline | mean__stored__k2 | base__fact_only | 50 | -2.0200 | [-3.79025, -0.38] |
| model_vs_simple_baseline | mean__stored__k2 | base__random__k1__fact_cases | 50 | -2.4200 | [-4.2, -0.85] |
| model_vs_simple_baseline | mean__stored__k2 | base__random__k1__fact_law_cases | 50 | -2.7200 | [-4.41, -1.1797500000000036] |
| model_vs_simple_baseline | mean__stored__k2 | base__random__k2__fact_cases | 50 | -2.3400 | [-4.06, -0.74] |
| model_vs_simple_baseline | mean__stored__k2 | base__random__k2__fact_law_cases | 50 | -2.4200 | [-4.11, -0.86] |
| model_vs_simple_baseline | mean__stored__k2 | base__stored__k1__fact_cases | 50 | -2.6600 | [-4.33025, -1.12] |
| model_vs_simple_baseline | mean__stored__k2 | base__stored__k1__fact_law_cases | 50 | -2.6200 | [-4.23, -1.12] |
| model_vs_simple_baseline | mean__stored__k2 | base__stored__k2__fact_cases | 50 | -2.7000 | [-4.44, -1.11] |
| model_vs_simple_baseline | mean__stored__k2 | base__stored__k2__fact_law_cases | 50 | -2.4600 | [-4.14025, -0.93] |
| model_vs_simple_baseline | mean__stored__k2 | guided__char24__k1__fact_cases | 50 | -2.4200 | [-4.070250000000001, -0.87] |
| model_vs_simple_baseline | mean__stored__k2 | guided__char24__k1__fact_law_cases | 50 | -2.5400 | [-4.41, -0.87] |
| model_vs_simple_baseline | mean__stored__k2 | guided__char24__k2__fact_cases | 50 | -2.5400 | [-4.27, -1.0] |
| model_vs_simple_baseline | mean__stored__k2 | guided__char24__k2__fact_law_cases | 50 | -2.3800 | [-4.07, -0.84] |
| model_vs_simple_baseline | mean__stored__k2 | guided__fact_law | 50 | -2.3000 | [-4.23, -0.54] |
| model_vs_simple_baseline | mean__stored__k2 | guided__fact_only | 50 | -1.9800 | [-3.7802499999999997, -0.33] |
| model_vs_simple_baseline | mean__stored__k2 | guided__random__k1__fact_cases | 50 | -2.5800 | [-4.27, -1.05] |
| model_vs_simple_baseline | mean__stored__k2 | guided__random__k1__fact_law_cases | 50 | -2.2200 | [-4.06025, -0.5797500000000037] |
| model_vs_simple_baseline | mean__stored__k2 | guided__random__k2__fact_cases | 50 | -2.6200 | [-4.39025, -1.02] |
| model_vs_simple_baseline | mean__stored__k2 | guided__random__k2__fact_law_cases | 50 | -2.5800 | [-4.29, -1.0297500000000037] |
| model_vs_simple_baseline | mean__stored__k2 | guided__stored__k1__fact_cases | 50 | -2.4600 | [-4.14, -0.93] |
| model_vs_simple_baseline | mean__stored__k2 | guided__stored__k1__fact_law_cases | 50 | -2.5000 | [-4.28, -0.88] |
| model_vs_simple_baseline | mean__stored__k2 | guided__stored__k2__fact_cases | 50 | -2.7000 | [-4.4, -1.1197500000000038] |
| model_vs_simple_baseline | mean__stored__k2 | guided__stored__k2__fact_law_cases | 50 | -2.6600 | [-4.4, -1.1] |
| model_vs_simple_baseline | mean__char24__k1 | base__char24__k1__fact_cases | 50 | -1.7200 | [-2.98, -0.54] |
| model_vs_simple_baseline | mean__char24__k1 | base__char24__k1__fact_law_cases | 50 | -1.8200 | [-3.08, -0.72] |
| model_vs_simple_baseline | mean__char24__k1 | base__char24__k2__fact_cases | 50 | -1.6000 | [-3.0404999999999998, -0.26] |
| model_vs_simple_baseline | mean__char24__k1 | base__char24__k2__fact_law_cases | 50 | -1.4000 | [-2.74, -0.17950000000000726] |
| model_vs_simple_baseline | mean__char24__k1 | base__fact_law | 50 | -1.1600 | [-2.6605, 0.2] |
| model_vs_simple_baseline | mean__char24__k1 | base__fact_only | 50 | -1.0000 | [-2.3, 0.32] |
| model_vs_simple_baseline | mean__char24__k1 | base__random__k1__fact_cases | 50 | -1.4000 | [-2.66, -0.26] |
| model_vs_simple_baseline | mean__char24__k1 | base__random__k1__fact_law_cases | 50 | -1.7000 | [-3.04, -0.5395000000000073] |
| model_vs_simple_baseline | mean__char24__k1 | base__random__k2__fact_cases | 50 | -1.3200 | [-2.56, -0.14] |
| model_vs_simple_baseline | mean__char24__k1 | base__random__k2__fact_law_cases | 50 | -1.4000 | [-2.68, -0.3] |
| model_vs_simple_baseline | mean__char24__k1 | base__stored__k1__fact_cases | 50 | -1.6400 | [-3.0, -0.38] |
| model_vs_simple_baseline | mean__char24__k1 | base__stored__k1__fact_law_cases | 50 | -1.6000 | [-2.88, -0.4] |
| model_vs_simple_baseline | mean__char24__k1 | base__stored__k2__fact_cases | 50 | -1.6800 | [-3.12, -0.32] |
| model_vs_simple_baseline | mean__char24__k1 | base__stored__k2__fact_law_cases | 50 | -1.4400 | [-2.78, -0.24] |
| model_vs_simple_baseline | mean__char24__k1 | guided__char24__k1__fact_cases | 50 | -1.4000 | [-2.7405, -0.24] |
| model_vs_simple_baseline | mean__char24__k1 | guided__char24__k1__fact_law_cases | 50 | -1.5200 | [-2.88, -0.32] |
| model_vs_simple_baseline | mean__char24__k1 | guided__char24__k2__fact_cases | 50 | -1.5200 | [-2.88, -0.36] |
| model_vs_simple_baseline | mean__char24__k1 | guided__char24__k2__fact_law_cases | 50 | -1.3600 | [-2.66, -0.16] |
| model_vs_simple_baseline | mean__char24__k1 | guided__fact_law | 50 | -1.2800 | [-2.8004999999999995, 0.18] |
| model_vs_simple_baseline | mean__char24__k1 | guided__fact_only | 50 | -0.9600 | [-2.3, 0.26] |
| model_vs_simple_baseline | mean__char24__k1 | guided__random__k1__fact_cases | 50 | -1.5600 | [-2.8, -0.42] |
| model_vs_simple_baseline | mean__char24__k1 | guided__random__k1__fact_law_cases | 50 | -1.2000 | [-2.5404999999999998, 0.06] |
| model_vs_simple_baseline | mean__char24__k1 | guided__random__k2__fact_cases | 50 | -1.6000 | [-2.8804999999999996, -0.42] |
| model_vs_simple_baseline | mean__char24__k1 | guided__random__k2__fact_law_cases | 50 | -1.5600 | [-2.84, -0.48] |
| model_vs_simple_baseline | mean__char24__k1 | guided__stored__k1__fact_cases | 50 | -1.4400 | [-2.76, -0.23950000000000726] |
| model_vs_simple_baseline | mean__char24__k1 | guided__stored__k1__fact_law_cases | 50 | -1.4800 | [-2.88, -0.2] |
| model_vs_simple_baseline | mean__char24__k1 | guided__stored__k2__fact_cases | 50 | -1.6800 | [-3.14, -0.34] |
| model_vs_simple_baseline | mean__char24__k1 | guided__stored__k2__fact_law_cases | 50 | -1.6400 | [-3.08, -0.34] |
| model_vs_simple_baseline | mean__char24__k2 | base__char24__k1__fact_cases | 50 | -2.1200 | [-3.51, -0.85] |
| model_vs_simple_baseline | mean__char24__k2 | base__char24__k1__fact_law_cases | 50 | -2.2200 | [-3.49, -1.06] |
| model_vs_simple_baseline | mean__char24__k2 | base__char24__k2__fact_cases | 50 | -2.0000 | [-3.42, -0.66] |
| model_vs_simple_baseline | mean__char24__k2 | base__char24__k2__fact_law_cases | 50 | -1.8000 | [-3.21, -0.52] |
| model_vs_simple_baseline | mean__char24__k2 | base__fact_law | 50 | -1.5600 | [-3.17, -0.09] |
| model_vs_simple_baseline | mean__char24__k2 | base__fact_only | 50 | -1.4000 | [-2.9, -0.04] |
| model_vs_simple_baseline | mean__char24__k2 | base__random__k1__fact_cases | 50 | -1.8000 | [-3.22, -0.4897500000000036] |
| model_vs_simple_baseline | mean__char24__k2 | base__random__k1__fact_law_cases | 50 | -2.1000 | [-3.47, -0.79] |
| model_vs_simple_baseline | mean__char24__k2 | base__random__k2__fact_cases | 50 | -1.7200 | [-3.19, -0.42] |
| model_vs_simple_baseline | mean__char24__k2 | base__random__k2__fact_law_cases | 50 | -1.8000 | [-3.20025, -0.52] |
| model_vs_simple_baseline | mean__char24__k2 | base__stored__k1__fact_cases | 50 | -2.0400 | [-3.43025, -0.77] |
| model_vs_simple_baseline | mean__char24__k2 | base__stored__k1__fact_law_cases | 50 | -2.0000 | [-3.39, -0.79] |
| model_vs_simple_baseline | mean__char24__k2 | base__stored__k2__fact_cases | 50 | -2.0800 | [-3.5502499999999997, -0.7697500000000037] |
| model_vs_simple_baseline | mean__char24__k2 | base__stored__k2__fact_law_cases | 50 | -1.8400 | [-3.2, -0.6] |
| model_vs_simple_baseline | mean__char24__k2 | guided__char24__k1__fact_cases | 50 | -1.8000 | [-3.21025, -0.5097500000000037] |
| model_vs_simple_baseline | mean__char24__k2 | guided__char24__k1__fact_law_cases | 50 | -1.9200 | [-3.42025, -0.54] |
| model_vs_simple_baseline | mean__char24__k2 | guided__char24__k2__fact_cases | 50 | -1.9200 | [-3.33, -0.6297500000000037] |
| model_vs_simple_baseline | mean__char24__k2 | guided__char24__k2__fact_law_cases | 50 | -1.7600 | [-3.08, -0.53] |
| model_vs_simple_baseline | mean__char24__k2 | guided__fact_law | 50 | -1.6800 | [-3.36, -0.21] |
| model_vs_simple_baseline | mean__char24__k2 | guided__fact_only | 50 | -1.3600 | [-2.85, 0.01] |
| model_vs_simple_baseline | mean__char24__k2 | guided__random__k1__fact_cases | 50 | -1.9600 | [-3.38, -0.61] |
| model_vs_simple_baseline | mean__char24__k2 | guided__random__k1__fact_law_cases | 50 | -1.6000 | [-3.11, -0.2] |
| model_vs_simple_baseline | mean__char24__k2 | guided__random__k2__fact_cases | 50 | -2.0000 | [-3.44, -0.71] |
| model_vs_simple_baseline | mean__char24__k2 | guided__random__k2__fact_law_cases | 50 | -1.9600 | [-3.3305, -0.67] |
| model_vs_simple_baseline | mean__char24__k2 | guided__stored__k1__fact_cases | 50 | -1.8400 | [-3.21, -0.5797500000000037] |
| model_vs_simple_baseline | mean__char24__k2 | guided__stored__k1__fact_law_cases | 50 | -1.8800 | [-3.3202499999999997, -0.54] |
| model_vs_simple_baseline | mean__char24__k2 | guided__stored__k2__fact_cases | 50 | -2.0800 | [-3.56025, -0.73] |
| model_vs_simple_baseline | mean__char24__k2 | guided__stored__k2__fact_law_cases | 50 | -2.0400 | [-3.5, -0.7197500000000037] |
| model_vs_simple_baseline | mean__random__k1 | base__char24__k1__fact_cases | 50 | -3.2200 | [-5.48, -1.6] |
| model_vs_simple_baseline | mean__random__k1 | base__char24__k1__fact_law_cases | 50 | -3.3200 | [-5.48, -1.72] |
| model_vs_simple_baseline | mean__random__k1 | base__char24__k2__fact_cases | 50 | -3.1000 | [-5.38, -1.3195000000000074] |
| model_vs_simple_baseline | mean__random__k1 | base__char24__k2__fact_law_cases | 50 | -2.9000 | [-5.140499999999999, -1.22] |
| model_vs_simple_baseline | mean__random__k1 | base__fact_law | 50 | -2.6600 | [-4.98, -0.76] |
| model_vs_simple_baseline | mean__random__k1 | base__fact_only | 50 | -2.5000 | [-4.7604999999999995, -0.72] |
| model_vs_simple_baseline | mean__random__k1 | base__random__k1__fact_cases | 50 | -2.9000 | [-5.12, -1.24] |
| model_vs_simple_baseline | mean__random__k1 | base__random__k1__fact_law_cases | 50 | -3.2000 | [-5.32, -1.62] |
| model_vs_simple_baseline | mean__random__k1 | base__random__k2__fact_cases | 50 | -2.8200 | [-5.08, -1.1995000000000073] |
| model_vs_simple_baseline | mean__random__k1 | base__random__k2__fact_law_cases | 50 | -2.9000 | [-5.1, -1.28] |
| model_vs_simple_baseline | mean__random__k1 | base__stored__k1__fact_cases | 50 | -3.1400 | [-5.24, -1.52] |
| model_vs_simple_baseline | mean__random__k1 | base__stored__k1__fact_law_cases | 50 | -3.1000 | [-5.32, -1.5195000000000074] |
| model_vs_simple_baseline | mean__random__k1 | base__stored__k2__fact_cases | 50 | -3.1800 | [-5.44, -1.32] |
| model_vs_simple_baseline | mean__random__k1 | base__stored__k2__fact_law_cases | 50 | -2.9400 | [-5.14, -1.28] |
| model_vs_simple_baseline | mean__random__k1 | guided__char24__k1__fact_cases | 50 | -2.9000 | [-5.14, -1.18] |
| model_vs_simple_baseline | mean__random__k1 | guided__char24__k1__fact_law_cases | 50 | -3.0200 | [-5.2805, -1.2995000000000074] |
| model_vs_simple_baseline | mean__random__k1 | guided__char24__k2__fact_cases | 50 | -3.0200 | [-5.3, -1.32] |
| model_vs_simple_baseline | mean__random__k1 | guided__char24__k2__fact_law_cases | 50 | -2.8600 | [-5.06, -1.2595000000000074] |
| model_vs_simple_baseline | mean__random__k1 | guided__fact_law | 50 | -2.7800 | [-5.14, -0.88] |
| model_vs_simple_baseline | mean__random__k1 | guided__fact_only | 50 | -2.4600 | [-4.8, -0.58] |
| model_vs_simple_baseline | mean__random__k1 | guided__random__k1__fact_cases | 50 | -3.0600 | [-5.22, -1.42] |
| model_vs_simple_baseline | mean__random__k1 | guided__random__k1__fact_law_cases | 50 | -2.7000 | [-4.96, -0.98] |
| model_vs_simple_baseline | mean__random__k1 | guided__random__k2__fact_cases | 50 | -3.1000 | [-5.34, -1.4795000000000074] |
| model_vs_simple_baseline | mean__random__k1 | guided__random__k2__fact_law_cases | 50 | -3.0600 | [-5.24, -1.4] |
| model_vs_simple_baseline | mean__random__k1 | guided__stored__k1__fact_cases | 50 | -2.9400 | [-5.18, -1.26] |
| model_vs_simple_baseline | mean__random__k1 | guided__stored__k1__fact_law_cases | 50 | -2.9800 | [-5.18, -1.26] |
| model_vs_simple_baseline | mean__random__k1 | guided__stored__k2__fact_cases | 50 | -3.1800 | [-5.4205, -1.44] |
| model_vs_simple_baseline | mean__random__k1 | guided__stored__k2__fact_law_cases | 50 | -3.1400 | [-5.34, -1.46] |
| model_vs_simple_baseline | mean__random__k2 | base__char24__k1__fact_cases | 50 | -3.6900 | [-6.30025, -1.72] |
| model_vs_simple_baseline | mean__random__k2 | base__char24__k1__fact_law_cases | 50 | -3.7900 | [-6.44, -1.79] |
| model_vs_simple_baseline | mean__random__k2 | base__char24__k2__fact_cases | 50 | -3.5700 | [-6.38, -1.38] |
| model_vs_simple_baseline | mean__random__k2 | base__char24__k2__fact_law_cases | 50 | -3.3700 | [-6.12025, -1.29] |
| model_vs_simple_baseline | mean__random__k2 | base__fact_law | 50 | -3.1300 | [-5.89025, -0.83] |
| model_vs_simple_baseline | mean__random__k2 | base__fact_only | 50 | -2.9700 | [-5.7905, -0.7897500000000037] |
| model_vs_simple_baseline | mean__random__k2 | base__random__k1__fact_cases | 50 | -3.3700 | [-6.03, -1.41] |
| model_vs_simple_baseline | mean__random__k2 | base__random__k1__fact_law_cases | 50 | -3.6700 | [-6.29, -1.68] |
| model_vs_simple_baseline | mean__random__k2 | base__random__k2__fact_cases | 50 | -3.2900 | [-5.89025, -1.33] |
| model_vs_simple_baseline | mean__random__k2 | base__random__k2__fact_law_cases | 50 | -3.3700 | [-5.95, -1.4097500000000036] |
| model_vs_simple_baseline | mean__random__k2 | base__stored__k1__fact_cases | 50 | -3.6100 | [-6.32, -1.6497500000000036] |
| model_vs_simple_baseline | mean__random__k2 | base__stored__k1__fact_law_cases | 50 | -3.5700 | [-6.23, -1.57] |
| model_vs_simple_baseline | mean__random__k2 | base__stored__k2__fact_cases | 50 | -3.6500 | [-6.42025, -1.45] |
| model_vs_simple_baseline | mean__random__k2 | base__stored__k2__fact_law_cases | 50 | -3.4100 | [-6.18, -1.37] |
| model_vs_simple_baseline | mean__random__k2 | guided__char24__k1__fact_cases | 50 | -3.3700 | [-6.01025, -1.32] |
| model_vs_simple_baseline | mean__random__k2 | guided__char24__k1__fact_law_cases | 50 | -3.4900 | [-6.17025, -1.3997500000000036] |
| model_vs_simple_baseline | mean__random__k2 | guided__char24__k2__fact_cases | 50 | -3.4900 | [-6.26, -1.43] |
| model_vs_simple_baseline | mean__random__k2 | guided__char24__k2__fact_law_cases | 50 | -3.3300 | [-5.9502500000000005, -1.28] |
| model_vs_simple_baseline | mean__random__k2 | guided__fact_law | 50 | -3.2500 | [-5.940250000000001, -0.91] |
| model_vs_simple_baseline | mean__random__k2 | guided__fact_only | 50 | -2.9300 | [-5.68025, -0.6897500000000036] |
| model_vs_simple_baseline | mean__random__k2 | guided__random__k1__fact_cases | 50 | -3.5300 | [-6.0, -1.51] |
| model_vs_simple_baseline | mean__random__k2 | guided__random__k1__fact_law_cases | 50 | -3.1700 | [-5.94, -0.98] |
| model_vs_simple_baseline | mean__random__k2 | guided__random__k2__fact_cases | 50 | -3.5700 | [-6.13, -1.58] |
| model_vs_simple_baseline | mean__random__k2 | guided__random__k2__fact_law_cases | 50 | -3.5300 | [-6.05, -1.64] |
| model_vs_simple_baseline | mean__random__k2 | guided__stored__k1__fact_cases | 50 | -3.4100 | [-6.13025, -1.36] |
| model_vs_simple_baseline | mean__random__k2 | guided__stored__k1__fact_law_cases | 50 | -3.4500 | [-6.13025, -1.3497500000000038] |
| model_vs_simple_baseline | mean__random__k2 | guided__stored__k2__fact_cases | 50 | -3.6500 | [-6.36, -1.52] |
| model_vs_simple_baseline | mean__random__k2 | guided__stored__k2__fact_law_cases | 50 | -3.6100 | [-6.24, -1.58] |

小于2个共同有效案件不计算区间；多重比较为探索性，尚未校正。完整三个指标区间见 paired_bootstrap.json。
