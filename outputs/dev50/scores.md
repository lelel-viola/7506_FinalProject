# Dev 实验评分

案件 50；条件 28；全组共同有效 50。

| 条件 | 完成率 | 有效n | MAE(月) | ≤3月 | ≤6月 |
| --- | ---: | ---: | ---: | ---: | ---: |
| base__char24__k1__fact_cases | 100.0% | 50 | 3.1200 | 0.7400 | 0.9000 |
| base__char24__k1__fact_law_cases | 100.0% | 50 | 2.9600 | 0.7400 | 0.9200 |
| base__char24__k2__fact_cases | 100.0% | 50 | 3.4200 | 0.7200 | 0.8800 |
| base__char24__k2__fact_law_cases | 100.0% | 50 | 3.0600 | 0.7400 | 0.9200 |
| base__fact_law | 100.0% | 50 | 3.8000 | 0.6800 | 0.8200 |
| base__fact_only | 100.0% | 50 | 3.6200 | 0.7000 | 0.8200 |
| base__random__k1__fact_cases | 100.0% | 50 | 3.3800 | 0.6800 | 0.8600 |
| base__random__k1__fact_law_cases | 100.0% | 50 | 3.5200 | 0.6800 | 0.8800 |
| base__random__k2__fact_cases | 100.0% | 50 | 3.4000 | 0.7400 | 0.9000 |
| base__random__k2__fact_law_cases | 100.0% | 50 | 3.1800 | 0.7400 | 0.9000 |
| base__stored__k1__fact_cases | 100.0% | 50 | 3.3000 | 0.7000 | 0.8800 |
| base__stored__k1__fact_law_cases | 100.0% | 50 | 3.4000 | 0.6800 | 0.9000 |
| base__stored__k2__fact_cases | 100.0% | 50 | 3.3000 | 0.7000 | 0.8800 |
| base__stored__k2__fact_law_cases | 100.0% | 50 | 2.9600 | 0.7400 | 0.9200 |
| guided__char24__k1__fact_cases | 100.0% | 50 | 3.4400 | 0.7200 | 0.8800 |
| guided__char24__k1__fact_law_cases | 100.0% | 50 | 3.2200 | 0.7000 | 0.8800 |
| guided__char24__k2__fact_cases | 100.0% | 50 | 3.1800 | 0.7600 | 0.8600 |
| guided__char24__k2__fact_law_cases | 100.0% | 50 | 3.2800 | 0.7200 | 0.9000 |
| guided__fact_law | 100.0% | 50 | 4.1400 | 0.6800 | 0.8600 |
| guided__fact_only | 100.0% | 50 | 4.0400 | 0.7000 | 0.8400 |
| guided__random__k1__fact_cases | 100.0% | 50 | 4.0400 | 0.6200 | 0.8200 |
| guided__random__k1__fact_law_cases | 100.0% | 50 | 3.6200 | 0.6400 | 0.8400 |
| guided__random__k2__fact_cases | 100.0% | 50 | 3.1200 | 0.7600 | 0.9000 |
| guided__random__k2__fact_law_cases | 100.0% | 50 | 3.5000 | 0.7400 | 0.8400 |
| guided__stored__k1__fact_cases | 100.0% | 50 | 3.6800 | 0.6600 | 0.8600 |
| guided__stored__k1__fact_law_cases | 100.0% | 50 | 3.6600 | 0.6400 | 0.8400 |
| guided__stored__k2__fact_cases | 100.0% | 50 | 3.2400 | 0.7200 | 0.8600 |
| guided__stored__k2__fact_law_cases | 100.0% | 50 | 3.4800 | 0.7000 | 0.8600 |

## 配对比较

差值为 B−A：MAE 负值有利于 B；命中率正值有利于 B。以下n为该对方法共同有效数。

| 类型 | A | B | n | MAE差值 | 95%区间 |
| --- | --- | --- | ---: | ---: | --- |
| law | base__fact_only | base__fact_law | 50 | 0.1800 | [-0.58, 1.08] |
| add_reference_cases | base__fact_only | base__random__k1__fact_cases | 50 | -0.2400 | [-0.92, 0.38] |
| add_reference_cases | base__fact_only | base__random__k2__fact_cases | 50 | -0.2200 | [-1.42, 1.2] |
| add_reference_cases | base__fact_only | base__stored__k1__fact_cases | 50 | -0.3200 | [-1.3, 0.5604999999999928] |
| add_reference_cases | base__fact_only | base__stored__k2__fact_cases | 50 | -0.3200 | [-1.24, 0.5] |
| add_reference_cases | base__fact_only | base__char24__k1__fact_cases | 50 | -0.5000 | [-1.42, 0.38049999999999273] |
| add_reference_cases | base__fact_only | base__char24__k2__fact_cases | 50 | -0.2000 | [-1.0, 0.5] |
| prompt | base__fact_only | guided__fact_only | 50 | 0.4200 | [-0.6, 1.62] |
| add_reference_cases | base__fact_law | base__random__k1__fact_law_cases | 50 | -0.2800 | [-1.16, 0.5] |
| add_reference_cases | base__fact_law | base__random__k2__fact_law_cases | 50 | -0.6200 | [-1.66, 0.3] |
| add_reference_cases | base__fact_law | base__stored__k1__fact_law_cases | 50 | -0.4000 | [-1.48, 0.64] |
| add_reference_cases | base__fact_law | base__stored__k2__fact_law_cases | 50 | -0.8400 | [-1.98, 0.22] |
| add_reference_cases | base__fact_law | base__char24__k1__fact_law_cases | 50 | -0.8400 | [-2.12, 0.26] |
| add_reference_cases | base__fact_law | base__char24__k2__fact_law_cases | 50 | -0.7400 | [-1.88, 0.3004999999999927] |
| prompt | base__fact_law | guided__fact_law | 50 | 0.3400 | [-0.24, 1.04] |
| law | base__random__k1__fact_cases | base__random__k1__fact_law_cases | 50 | 0.1400 | [-0.32, 0.6] |
| k | base__random__k1__fact_cases | base__random__k2__fact_cases | 50 | 0.0200 | [-0.68, 0.96] |
| method | base__random__k1__fact_cases | base__stored__k1__fact_cases | 50 | -0.0800 | [-0.88, 0.64] |
| method | base__random__k1__fact_cases | base__char24__k1__fact_cases | 50 | -0.2600 | [-1.04, 0.42] |
| prompt | base__random__k1__fact_cases | guided__random__k1__fact_cases | 50 | 0.6600 | [0.2, 1.18] |
| k | base__random__k1__fact_law_cases | base__random__k2__fact_law_cases | 50 | -0.3400 | [-1.02, 0.24] |
| method | base__random__k1__fact_law_cases | base__stored__k1__fact_law_cases | 50 | -0.1200 | [-0.92, 0.56] |
| method | base__random__k1__fact_law_cases | base__char24__k1__fact_law_cases | 50 | -0.5600 | [-1.36, 0.14] |
| prompt | base__random__k1__fact_law_cases | guided__random__k1__fact_law_cases | 50 | 0.1000 | [-0.64, 0.82] |
| law | base__random__k2__fact_cases | base__random__k2__fact_law_cases | 50 | -0.2200 | [-1.4, 0.62] |
| method | base__random__k2__fact_cases | base__stored__k2__fact_cases | 50 | -0.1000 | [-1.06, 0.62] |
| method | base__random__k2__fact_cases | base__char24__k2__fact_cases | 50 | 0.0200 | [-1.3, 1.04] |
| prompt | base__random__k2__fact_cases | guided__random__k2__fact_cases | 50 | -0.2800 | [-0.94, 0.2] |
| method | base__random__k2__fact_law_cases | base__stored__k2__fact_law_cases | 50 | -0.2200 | [-0.94, 0.38] |
| method | base__random__k2__fact_law_cases | base__char24__k2__fact_law_cases | 50 | -0.1200 | [-0.88, 0.5] |
| prompt | base__random__k2__fact_law_cases | guided__random__k2__fact_law_cases | 50 | 0.3200 | [-0.24, 1.0] |
| law | base__stored__k1__fact_cases | base__stored__k1__fact_law_cases | 50 | 0.1000 | [-0.6, 0.82] |
| k | base__stored__k1__fact_cases | base__stored__k2__fact_cases | 50 | 0.0000 | [-0.64, 0.74] |
| method | base__stored__k1__fact_cases | base__char24__k1__fact_cases | 50 | -0.1800 | [-0.4, -0.02] |
| prompt | base__stored__k1__fact_cases | guided__stored__k1__fact_cases | 50 | 0.3800 | [-0.08, 1.0004999999999926] |
| k | base__stored__k1__fact_law_cases | base__stored__k2__fact_law_cases | 50 | -0.4400 | [-1.3, 0.4] |
| method | base__stored__k1__fact_law_cases | base__char24__k1__fact_law_cases | 50 | -0.4400 | [-0.8, -0.14] |
| prompt | base__stored__k1__fact_law_cases | guided__stored__k1__fact_law_cases | 50 | 0.2600 | [-0.54, 1.1] |
| law | base__stored__k2__fact_cases | base__stored__k2__fact_law_cases | 50 | -0.3400 | [-0.96, 0.14] |
| method | base__stored__k2__fact_cases | base__char24__k2__fact_cases | 50 | 0.1200 | [-0.42, 0.76] |
| prompt | base__stored__k2__fact_cases | guided__stored__k2__fact_cases | 50 | -0.0600 | [-0.26, 0.12] |
| method | base__stored__k2__fact_law_cases | base__char24__k2__fact_law_cases | 50 | 0.1000 | [-0.14, 0.32] |
| prompt | base__stored__k2__fact_law_cases | guided__stored__k2__fact_law_cases | 50 | 0.5200 | [-0.04, 1.22] |
| law | base__char24__k1__fact_cases | base__char24__k1__fact_law_cases | 50 | -0.1600 | [-0.9, 0.64] |
| k | base__char24__k1__fact_cases | base__char24__k2__fact_cases | 50 | 0.3000 | [-0.56, 1.26] |
| prompt | base__char24__k1__fact_cases | guided__char24__k1__fact_cases | 50 | 0.3200 | [-0.16, 0.96] |
| k | base__char24__k1__fact_law_cases | base__char24__k2__fact_law_cases | 50 | 0.1000 | [-0.7204999999999998, 0.94] |
| prompt | base__char24__k1__fact_law_cases | guided__char24__k1__fact_law_cases | 50 | 0.2600 | [-0.6, 1.16] |
| law | base__char24__k2__fact_cases | base__char24__k2__fact_law_cases | 50 | -0.3600 | [-1.14, 0.2] |
| prompt | base__char24__k2__fact_cases | guided__char24__k2__fact_cases | 50 | -0.2400 | [-0.84, 0.24] |
| prompt | base__char24__k2__fact_law_cases | guided__char24__k2__fact_law_cases | 50 | 0.2200 | [-0.32, 0.92] |
| law | guided__fact_only | guided__fact_law | 50 | 0.1000 | [-0.38, 0.62] |
| add_reference_cases | guided__fact_only | guided__random__k1__fact_cases | 50 | 0.0000 | [-1.1204999999999998, 0.96] |
| add_reference_cases | guided__fact_only | guided__random__k2__fact_cases | 50 | -0.9200 | [-2.3, 0.34] |
| add_reference_cases | guided__fact_only | guided__stored__k1__fact_cases | 50 | -0.3600 | [-1.64, 0.72] |
| add_reference_cases | guided__fact_only | guided__stored__k2__fact_cases | 50 | -0.8000 | [-2.12, 0.32] |
| add_reference_cases | guided__fact_only | guided__char24__k1__fact_cases | 50 | -0.6000 | [-1.84, 0.5] |
| add_reference_cases | guided__fact_only | guided__char24__k2__fact_cases | 50 | -0.8600 | [-2.16, 0.3] |
| add_reference_cases | guided__fact_law | guided__random__k1__fact_law_cases | 50 | -0.5200 | [-1.66, 0.46] |
| add_reference_cases | guided__fact_law | guided__random__k2__fact_law_cases | 50 | -0.6400 | [-2.1, 0.64] |
| add_reference_cases | guided__fact_law | guided__stored__k1__fact_law_cases | 50 | -0.4800 | [-1.88, 0.7] |
| add_reference_cases | guided__fact_law | guided__stored__k2__fact_law_cases | 50 | -0.6600 | [-2.16, 0.7] |
| add_reference_cases | guided__fact_law | guided__char24__k1__fact_law_cases | 50 | -0.9200 | [-2.32, 0.26] |
| add_reference_cases | guided__fact_law | guided__char24__k2__fact_law_cases | 50 | -0.8600 | [-2.28, 0.44] |
| law | guided__random__k1__fact_cases | guided__random__k1__fact_law_cases | 50 | -0.4200 | [-0.92, 0.02] |
| k | guided__random__k1__fact_cases | guided__random__k2__fact_cases | 50 | -0.9200 | [-1.68, -0.16] |
| method | guided__random__k1__fact_cases | guided__stored__k1__fact_cases | 50 | -0.3600 | [-0.92, 0.16] |
| method | guided__random__k1__fact_cases | guided__char24__k1__fact_cases | 50 | -0.6000 | [-1.12, -0.12] |
| k | guided__random__k1__fact_law_cases | guided__random__k2__fact_law_cases | 50 | -0.1200 | [-0.68, 0.46] |
| method | guided__random__k1__fact_law_cases | guided__stored__k1__fact_law_cases | 50 | 0.0400 | [-0.46, 0.48] |
| method | guided__random__k1__fact_law_cases | guided__char24__k1__fact_law_cases | 50 | -0.4000 | [-0.98, 0.08] |
| law | guided__random__k2__fact_cases | guided__random__k2__fact_law_cases | 50 | 0.3800 | [-0.06, 0.86] |
| method | guided__random__k2__fact_cases | guided__stored__k2__fact_cases | 50 | 0.1200 | [-0.42, 0.66] |
| method | guided__random__k2__fact_cases | guided__char24__k2__fact_cases | 50 | 0.0600 | [-0.68, 0.7] |
| method | guided__random__k2__fact_law_cases | guided__stored__k2__fact_law_cases | 50 | -0.0200 | [-0.58, 0.58] |
| method | guided__random__k2__fact_law_cases | guided__char24__k2__fact_law_cases | 50 | -0.2200 | [-0.96, 0.46] |
| law | guided__stored__k1__fact_cases | guided__stored__k1__fact_law_cases | 50 | -0.0200 | [-0.2, 0.16] |
| k | guided__stored__k1__fact_cases | guided__stored__k2__fact_cases | 50 | -0.4400 | [-0.82, -0.1] |
| method | guided__stored__k1__fact_cases | guided__char24__k1__fact_cases | 50 | -0.2400 | [-0.6, 0.02] |
| k | guided__stored__k1__fact_law_cases | guided__stored__k2__fact_law_cases | 50 | -0.1800 | [-0.62, 0.3] |
| method | guided__stored__k1__fact_law_cases | guided__char24__k1__fact_law_cases | 50 | -0.4400 | [-0.88, -0.08] |
| law | guided__stored__k2__fact_cases | guided__stored__k2__fact_law_cases | 50 | 0.2400 | [-0.16, 0.78] |
| method | guided__stored__k2__fact_cases | guided__char24__k2__fact_cases | 50 | -0.0600 | [-0.4, 0.22] |
| method | guided__stored__k2__fact_law_cases | guided__char24__k2__fact_law_cases | 50 | -0.2000 | [-0.54, 0.06049999999999272] |
| law | guided__char24__k1__fact_cases | guided__char24__k1__fact_law_cases | 50 | -0.2200 | [-0.7, 0.2] |
| k | guided__char24__k1__fact_cases | guided__char24__k2__fact_cases | 50 | -0.2600 | [-0.8, 0.3] |
| k | guided__char24__k1__fact_law_cases | guided__char24__k2__fact_law_cases | 50 | 0.0600 | [-0.34, 0.52] |
| law | guided__char24__k2__fact_cases | guided__char24__k2__fact_law_cases | 50 | 0.1000 | [-0.38, 0.68] |
| model_vs_simple_baseline | pool_median | base__char24__k1__fact_cases | 50 | -1.9000 | [-3.26, -0.72] |
| model_vs_simple_baseline | pool_median | base__char24__k1__fact_law_cases | 50 | -2.0600 | [-3.58, -0.74] |
| model_vs_simple_baseline | pool_median | base__char24__k2__fact_cases | 50 | -1.6000 | [-2.9, -0.46] |
| model_vs_simple_baseline | pool_median | base__char24__k2__fact_law_cases | 50 | -1.9600 | [-3.2804999999999995, -0.76] |
| model_vs_simple_baseline | pool_median | base__fact_law | 50 | -1.2200 | [-2.66, 0.06] |
| model_vs_simple_baseline | pool_median | base__fact_only | 50 | -1.4000 | [-2.88, -0.12] |
| model_vs_simple_baseline | pool_median | base__random__k1__fact_cases | 50 | -1.6400 | [-2.98, -0.5] |
| model_vs_simple_baseline | pool_median | base__random__k1__fact_law_cases | 50 | -1.5000 | [-2.72, -0.42] |
| model_vs_simple_baseline | pool_median | base__random__k2__fact_cases | 50 | -1.6200 | [-3.18, 0.0] |
| model_vs_simple_baseline | pool_median | base__random__k2__fact_law_cases | 50 | -1.8400 | [-3.02, -0.8] |
| model_vs_simple_baseline | pool_median | base__stored__k1__fact_cases | 50 | -1.7200 | [-3.1005, -0.5195000000000073] |
| model_vs_simple_baseline | pool_median | base__stored__k1__fact_law_cases | 50 | -1.6200 | [-3.14, -0.28] |
| model_vs_simple_baseline | pool_median | base__stored__k2__fact_cases | 50 | -1.7200 | [-2.96, -0.64] |
| model_vs_simple_baseline | pool_median | base__stored__k2__fact_law_cases | 50 | -2.0600 | [-3.3804999999999996, -0.9] |
| model_vs_simple_baseline | pool_median | guided__char24__k1__fact_cases | 50 | -1.5800 | [-2.76, -0.54] |
| model_vs_simple_baseline | pool_median | guided__char24__k1__fact_law_cases | 50 | -1.8000 | [-2.98, -0.78] |
| model_vs_simple_baseline | pool_median | guided__char24__k2__fact_cases | 50 | -1.8400 | [-3.12, -0.78] |
| model_vs_simple_baseline | pool_median | guided__char24__k2__fact_law_cases | 50 | -1.7400 | [-2.84, -0.8] |
| model_vs_simple_baseline | pool_median | guided__fact_law | 50 | -0.8800 | [-2.48, 0.62] |
| model_vs_simple_baseline | pool_median | guided__fact_only | 50 | -0.9800 | [-2.58, 0.5404999999999928] |
| model_vs_simple_baseline | pool_median | guided__random__k1__fact_cases | 50 | -0.9800 | [-2.3, 0.1] |
| model_vs_simple_baseline | pool_median | guided__random__k1__fact_law_cases | 50 | -1.4000 | [-2.6205, -0.36] |
| model_vs_simple_baseline | pool_median | guided__random__k2__fact_cases | 50 | -1.9000 | [-3.34, -0.6] |
| model_vs_simple_baseline | pool_median | guided__random__k2__fact_law_cases | 50 | -1.5200 | [-2.8, -0.32] |
| model_vs_simple_baseline | pool_median | guided__stored__k1__fact_cases | 50 | -1.3400 | [-2.5604999999999998, -0.24] |
| model_vs_simple_baseline | pool_median | guided__stored__k1__fact_law_cases | 50 | -1.3600 | [-2.62, -0.3] |
| model_vs_simple_baseline | pool_median | guided__stored__k2__fact_cases | 50 | -1.7800 | [-3.0604999999999998, -0.64] |
| model_vs_simple_baseline | pool_median | guided__stored__k2__fact_law_cases | 50 | -1.5400 | [-2.72, -0.5] |
| model_vs_simple_baseline | mean__stored__k1 | base__char24__k1__fact_cases | 50 | -3.8000 | [-6.4, -1.5395000000000074] |
| model_vs_simple_baseline | mean__stored__k1 | base__char24__k1__fact_law_cases | 50 | -3.9600 | [-6.64, -1.68] |
| model_vs_simple_baseline | mean__stored__k1 | base__char24__k2__fact_cases | 50 | -3.5000 | [-6.1205, -1.32] |
| model_vs_simple_baseline | mean__stored__k1 | base__char24__k2__fact_law_cases | 50 | -3.8600 | [-6.48, -1.66] |
| model_vs_simple_baseline | mean__stored__k1 | base__fact_law | 50 | -3.1200 | [-5.8, -0.8] |
| model_vs_simple_baseline | mean__stored__k1 | base__fact_only | 50 | -3.3000 | [-6.0, -1.0] |
| model_vs_simple_baseline | mean__stored__k1 | base__random__k1__fact_cases | 50 | -3.5400 | [-6.22, -1.2595000000000074] |
| model_vs_simple_baseline | mean__stored__k1 | base__random__k1__fact_law_cases | 50 | -3.4000 | [-5.88, -1.28] |
| model_vs_simple_baseline | mean__stored__k1 | base__random__k2__fact_cases | 50 | -3.5200 | [-6.3, -1.0195000000000074] |
| model_vs_simple_baseline | mean__stored__k1 | base__random__k2__fact_law_cases | 50 | -3.7400 | [-6.2405, -1.48] |
| model_vs_simple_baseline | mean__stored__k1 | base__stored__k1__fact_cases | 50 | -3.6200 | [-6.2405, -1.36] |
| model_vs_simple_baseline | mean__stored__k1 | base__stored__k1__fact_law_cases | 50 | -3.5200 | [-6.04, -1.36] |
| model_vs_simple_baseline | mean__stored__k1 | base__stored__k2__fact_cases | 50 | -3.6200 | [-6.2, -1.44] |
| model_vs_simple_baseline | mean__stored__k1 | base__stored__k2__fact_law_cases | 50 | -3.9600 | [-6.5005, -1.8795000000000073] |
| model_vs_simple_baseline | mean__stored__k1 | guided__char24__k1__fact_cases | 50 | -3.4800 | [-6.1, -1.22] |
| model_vs_simple_baseline | mean__stored__k1 | guided__char24__k1__fact_law_cases | 50 | -3.7000 | [-6.4, -1.4795000000000074] |
| model_vs_simple_baseline | mean__stored__k1 | guided__char24__k2__fact_cases | 50 | -3.7400 | [-6.32, -1.62] |
| model_vs_simple_baseline | mean__stored__k1 | guided__char24__k2__fact_law_cases | 50 | -3.6400 | [-6.180499999999999, -1.56] |
| model_vs_simple_baseline | mean__stored__k1 | guided__fact_law | 50 | -2.7800 | [-5.4605, -0.26] |
| model_vs_simple_baseline | mean__stored__k1 | guided__fact_only | 50 | -2.8800 | [-5.62, -0.36] |
| model_vs_simple_baseline | mean__stored__k1 | guided__random__k1__fact_cases | 50 | -2.8800 | [-5.48, -0.68] |
| model_vs_simple_baseline | mean__stored__k1 | guided__random__k1__fact_law_cases | 50 | -3.3000 | [-5.98, -1.04] |
| model_vs_simple_baseline | mean__stored__k1 | guided__random__k2__fact_cases | 50 | -3.8000 | [-6.46, -1.52] |
| model_vs_simple_baseline | mean__stored__k1 | guided__random__k2__fact_law_cases | 50 | -3.4200 | [-6.12, -1.22] |
| model_vs_simple_baseline | mean__stored__k1 | guided__stored__k1__fact_cases | 50 | -3.2400 | [-5.78, -1.04] |
| model_vs_simple_baseline | mean__stored__k1 | guided__stored__k1__fact_law_cases | 50 | -3.2600 | [-5.76, -1.08] |
| model_vs_simple_baseline | mean__stored__k1 | guided__stored__k2__fact_cases | 50 | -3.6800 | [-6.4, -1.5] |
| model_vs_simple_baseline | mean__stored__k1 | guided__stored__k2__fact_law_cases | 50 | -3.4400 | [-6.0005, -1.36] |
| model_vs_simple_baseline | mean__stored__k2 | base__char24__k1__fact_cases | 50 | -3.0800 | [-4.9902500000000005, -1.36] |
| model_vs_simple_baseline | mean__stored__k2 | base__char24__k1__fact_law_cases | 50 | -3.2400 | [-5.24, -1.49] |
| model_vs_simple_baseline | mean__stored__k2 | base__char24__k2__fact_cases | 50 | -2.7800 | [-4.67, -1.1397500000000036] |
| model_vs_simple_baseline | mean__stored__k2 | base__char24__k2__fact_law_cases | 50 | -3.1400 | [-5.0, -1.44] |
| model_vs_simple_baseline | mean__stored__k2 | base__fact_law | 50 | -2.4000 | [-4.43025, -0.47] |
| model_vs_simple_baseline | mean__stored__k2 | base__fact_only | 50 | -2.5800 | [-4.58, -0.79] |
| model_vs_simple_baseline | mean__stored__k2 | base__random__k1__fact_cases | 50 | -2.8200 | [-4.80025, -1.0997500000000038] |
| model_vs_simple_baseline | mean__stored__k2 | base__random__k1__fact_law_cases | 50 | -2.6800 | [-4.51, -1.03] |
| model_vs_simple_baseline | mean__stored__k2 | base__random__k2__fact_cases | 50 | -2.8000 | [-4.91, -0.62] |
| model_vs_simple_baseline | mean__stored__k2 | base__random__k2__fact_law_cases | 50 | -3.0200 | [-4.85, -1.38] |
| model_vs_simple_baseline | mean__stored__k2 | base__stored__k1__fact_cases | 50 | -2.9000 | [-4.8305, -1.1197500000000038] |
| model_vs_simple_baseline | mean__stored__k2 | base__stored__k1__fact_law_cases | 50 | -2.8000 | [-4.71, -1.0497500000000037] |
| model_vs_simple_baseline | mean__stored__k2 | base__stored__k2__fact_cases | 50 | -2.9000 | [-4.72025, -1.28] |
| model_vs_simple_baseline | mean__stored__k2 | base__stored__k2__fact_law_cases | 50 | -3.2400 | [-5.04025, -1.64] |
| model_vs_simple_baseline | mean__stored__k2 | guided__char24__k1__fact_cases | 50 | -2.7600 | [-4.52, -1.1] |
| model_vs_simple_baseline | mean__stored__k2 | guided__char24__k1__fact_law_cases | 50 | -2.9800 | [-4.80025, -1.38] |
| model_vs_simple_baseline | mean__stored__k2 | guided__char24__k2__fact_cases | 50 | -3.0200 | [-4.86, -1.3997500000000036] |
| model_vs_simple_baseline | mean__stored__k2 | guided__char24__k2__fact_law_cases | 50 | -2.9200 | [-4.62, -1.43] |
| model_vs_simple_baseline | mean__stored__k2 | guided__fact_law | 50 | -2.0600 | [-4.3, 0.11] |
| model_vs_simple_baseline | mean__stored__k2 | guided__fact_only | 50 | -2.1600 | [-4.47, 0.010249999999996363] |
| model_vs_simple_baseline | mean__stored__k2 | guided__random__k1__fact_cases | 50 | -2.1600 | [-4.03, -0.43] |
| model_vs_simple_baseline | mean__stored__k2 | guided__random__k1__fact_law_cases | 50 | -2.5800 | [-4.54025, -0.89] |
| model_vs_simple_baseline | mean__stored__k2 | guided__random__k2__fact_cases | 50 | -3.0800 | [-5.08025, -1.21] |
| model_vs_simple_baseline | mean__stored__k2 | guided__random__k2__fact_law_cases | 50 | -2.7000 | [-4.64, -0.97] |
| model_vs_simple_baseline | mean__stored__k2 | guided__stored__k1__fact_cases | 50 | -2.5200 | [-4.34025, -0.93] |
| model_vs_simple_baseline | mean__stored__k2 | guided__stored__k1__fact_law_cases | 50 | -2.5400 | [-4.32, -0.97] |
| model_vs_simple_baseline | mean__stored__k2 | guided__stored__k2__fact_cases | 50 | -2.9600 | [-4.79, -1.36] |
| model_vs_simple_baseline | mean__stored__k2 | guided__stored__k2__fact_law_cases | 50 | -2.7200 | [-4.42025, -1.2] |
| model_vs_simple_baseline | mean__char24__k1 | base__char24__k1__fact_cases | 50 | -2.0600 | [-3.74, -0.62] |
| model_vs_simple_baseline | mean__char24__k1 | base__char24__k1__fact_law_cases | 50 | -2.2200 | [-3.84, -0.78] |
| model_vs_simple_baseline | mean__char24__k1 | base__char24__k2__fact_cases | 50 | -1.7600 | [-3.18, -0.52] |
| model_vs_simple_baseline | mean__char24__k1 | base__char24__k2__fact_law_cases | 50 | -2.1200 | [-3.66, -0.74] |
| model_vs_simple_baseline | mean__char24__k1 | base__fact_law | 50 | -1.3800 | [-3.1, 0.14] |
| model_vs_simple_baseline | mean__char24__k1 | base__fact_only | 50 | -1.5600 | [-3.22, -0.06] |
| model_vs_simple_baseline | mean__char24__k1 | base__random__k1__fact_cases | 50 | -1.8000 | [-3.42, -0.4] |
| model_vs_simple_baseline | mean__char24__k1 | base__random__k1__fact_law_cases | 50 | -1.6600 | [-3.2, -0.4] |
| model_vs_simple_baseline | mean__char24__k1 | base__random__k2__fact_cases | 50 | -1.7800 | [-3.58, 0.06] |
| model_vs_simple_baseline | mean__char24__k1 | base__random__k2__fact_law_cases | 50 | -2.0000 | [-3.54, -0.64] |
| model_vs_simple_baseline | mean__char24__k1 | base__stored__k1__fact_cases | 50 | -1.8800 | [-3.64, -0.35950000000000726] |
| model_vs_simple_baseline | mean__char24__k1 | base__stored__k1__fact_law_cases | 50 | -1.7800 | [-3.42, -0.34] |
| model_vs_simple_baseline | mean__char24__k1 | base__stored__k2__fact_cases | 50 | -1.8800 | [-3.42, -0.48] |
| model_vs_simple_baseline | mean__char24__k1 | base__stored__k2__fact_law_cases | 50 | -2.2200 | [-3.78, -0.82] |
| model_vs_simple_baseline | mean__char24__k1 | guided__char24__k1__fact_cases | 50 | -1.7400 | [-3.26, -0.47950000000000725] |
| model_vs_simple_baseline | mean__char24__k1 | guided__char24__k1__fact_law_cases | 50 | -1.9600 | [-3.42, -0.72] |
| model_vs_simple_baseline | mean__char24__k1 | guided__char24__k2__fact_cases | 50 | -2.0000 | [-3.58, -0.7] |
| model_vs_simple_baseline | mean__char24__k1 | guided__char24__k2__fact_law_cases | 50 | -1.9000 | [-3.24, -0.76] |
| model_vs_simple_baseline | mean__char24__k1 | guided__fact_law | 50 | -1.0400 | [-2.88, 0.7604999999999927] |
| model_vs_simple_baseline | mean__char24__k1 | guided__fact_only | 50 | -1.1400 | [-3.04, 0.7] |
| model_vs_simple_baseline | mean__char24__k1 | guided__random__k1__fact_cases | 50 | -1.1400 | [-2.72, 0.28] |
| model_vs_simple_baseline | mean__char24__k1 | guided__random__k1__fact_law_cases | 50 | -1.5600 | [-3.0404999999999998, -0.26] |
| model_vs_simple_baseline | mean__char24__k1 | guided__random__k2__fact_cases | 50 | -2.0600 | [-3.8, -0.48] |
| model_vs_simple_baseline | mean__char24__k1 | guided__random__k2__fact_law_cases | 50 | -1.6800 | [-3.26, -0.3195000000000073] |
| model_vs_simple_baseline | mean__char24__k1 | guided__stored__k1__fact_cases | 50 | -1.5000 | [-3.0404999999999998, -0.14] |
| model_vs_simple_baseline | mean__char24__k1 | guided__stored__k1__fact_law_cases | 50 | -1.5200 | [-3.02, -0.16] |
| model_vs_simple_baseline | mean__char24__k1 | guided__stored__k2__fact_cases | 50 | -1.9400 | [-3.54, -0.54] |
| model_vs_simple_baseline | mean__char24__k1 | guided__stored__k2__fact_law_cases | 50 | -1.7000 | [-3.06, -0.5] |
| model_vs_simple_baseline | mean__char24__k2 | base__char24__k1__fact_cases | 50 | -2.4600 | [-4.19, -0.9] |
| model_vs_simple_baseline | mean__char24__k2 | base__char24__k1__fact_law_cases | 50 | -2.6200 | [-4.32, -1.0297500000000037] |
| model_vs_simple_baseline | mean__char24__k2 | base__char24__k2__fact_cases | 50 | -2.1600 | [-3.71025, -0.75] |
| model_vs_simple_baseline | mean__char24__k2 | base__char24__k2__fact_law_cases | 50 | -2.5200 | [-4.09, -1.12] |
| model_vs_simple_baseline | mean__char24__k2 | base__fact_law | 50 | -1.7800 | [-3.69, -0.1] |
| model_vs_simple_baseline | mean__char24__k2 | base__fact_only | 50 | -1.9600 | [-3.74, -0.36975000000000363] |
| model_vs_simple_baseline | mean__char24__k2 | base__random__k1__fact_cases | 50 | -2.2000 | [-3.91, -0.72] |
| model_vs_simple_baseline | mean__char24__k2 | base__random__k1__fact_law_cases | 50 | -2.0600 | [-3.60025, -0.61] |
| model_vs_simple_baseline | mean__char24__k2 | base__random__k2__fact_cases | 50 | -2.1800 | [-4.13, -0.24] |
| model_vs_simple_baseline | mean__char24__k2 | base__random__k2__fact_law_cases | 50 | -2.4000 | [-4.01025, -0.9697500000000037] |
| model_vs_simple_baseline | mean__char24__k2 | base__stored__k1__fact_cases | 50 | -2.2800 | [-4.02, -0.7897500000000037] |
| model_vs_simple_baseline | mean__char24__k2 | base__stored__k1__fact_law_cases | 50 | -2.1800 | [-3.93025, -0.64] |
| model_vs_simple_baseline | mean__char24__k2 | base__stored__k2__fact_cases | 50 | -2.2800 | [-3.8602499999999997, -0.9] |
| model_vs_simple_baseline | mean__char24__k2 | base__stored__k2__fact_law_cases | 50 | -2.6200 | [-4.19, -1.24] |
| model_vs_simple_baseline | mean__char24__k2 | guided__char24__k1__fact_cases | 50 | -2.1400 | [-3.7, -0.79] |
| model_vs_simple_baseline | mean__char24__k2 | guided__char24__k1__fact_law_cases | 50 | -2.3600 | [-3.88, -1.05] |
| model_vs_simple_baseline | mean__char24__k2 | guided__char24__k2__fact_cases | 50 | -2.4000 | [-3.95, -1.0597500000000037] |
| model_vs_simple_baseline | mean__char24__k2 | guided__char24__k2__fact_law_cases | 50 | -2.3000 | [-3.65, -1.12] |
| model_vs_simple_baseline | mean__char24__k2 | guided__fact_law | 50 | -1.4400 | [-3.47, 0.5402499999999963] |
| model_vs_simple_baseline | mean__char24__k2 | guided__fact_only | 50 | -1.5400 | [-3.53, 0.39] |
| model_vs_simple_baseline | mean__char24__k2 | guided__random__k1__fact_cases | 50 | -1.5400 | [-3.26, -0.03] |
| model_vs_simple_baseline | mean__char24__k2 | guided__random__k1__fact_law_cases | 50 | -1.9600 | [-3.59, -0.56] |
| model_vs_simple_baseline | mean__char24__k2 | guided__random__k2__fact_cases | 50 | -2.4600 | [-4.23, -0.89] |
| model_vs_simple_baseline | mean__char24__k2 | guided__random__k2__fact_law_cases | 50 | -2.0800 | [-3.70025, -0.5697500000000036] |
| model_vs_simple_baseline | mean__char24__k2 | guided__stored__k1__fact_cases | 50 | -1.9000 | [-3.41025, -0.52] |
| model_vs_simple_baseline | mean__char24__k2 | guided__stored__k1__fact_law_cases | 50 | -1.9200 | [-3.45025, -0.5397500000000037] |
| model_vs_simple_baseline | mean__char24__k2 | guided__stored__k2__fact_cases | 50 | -2.3400 | [-3.93, -0.91] |
| model_vs_simple_baseline | mean__char24__k2 | guided__stored__k2__fact_law_cases | 50 | -2.1000 | [-3.51, -0.84] |
| model_vs_simple_baseline | mean__random__k1 | base__char24__k1__fact_cases | 50 | -3.5600 | [-5.86, -1.8] |
| model_vs_simple_baseline | mean__random__k1 | base__char24__k1__fact_law_cases | 50 | -3.7200 | [-6.04, -1.74] |
| model_vs_simple_baseline | mean__random__k1 | base__char24__k2__fact_cases | 50 | -3.2600 | [-5.58, -1.38] |
| model_vs_simple_baseline | mean__random__k1 | base__char24__k2__fact_law_cases | 50 | -3.6200 | [-5.9, -1.84] |
| model_vs_simple_baseline | mean__random__k1 | base__fact_law | 50 | -2.8800 | [-5.28, -0.9395000000000072] |
| model_vs_simple_baseline | mean__random__k1 | base__fact_only | 50 | -3.0600 | [-5.4605, -1.06] |
| model_vs_simple_baseline | mean__random__k1 | base__random__k1__fact_cases | 50 | -3.3000 | [-5.5405, -1.48] |
| model_vs_simple_baseline | mean__random__k1 | base__random__k1__fact_law_cases | 50 | -3.1600 | [-5.42, -1.4] |
| model_vs_simple_baseline | mean__random__k1 | base__random__k2__fact_cases | 50 | -3.2800 | [-5.8004999999999995, -1.16] |
| model_vs_simple_baseline | mean__random__k1 | base__random__k2__fact_law_cases | 50 | -3.5000 | [-5.7005, -1.84] |
| model_vs_simple_baseline | mean__random__k1 | base__stored__k1__fact_cases | 50 | -3.3800 | [-5.62, -1.6] |
| model_vs_simple_baseline | mean__random__k1 | base__stored__k1__fact_law_cases | 50 | -3.2800 | [-5.7204999999999995, -1.34] |
| model_vs_simple_baseline | mean__random__k1 | base__stored__k2__fact_cases | 50 | -3.3800 | [-5.5805, -1.5995000000000075] |
| model_vs_simple_baseline | mean__random__k1 | base__stored__k2__fact_law_cases | 50 | -3.7200 | [-5.98, -1.96] |
| model_vs_simple_baseline | mean__random__k1 | guided__char24__k1__fact_cases | 50 | -3.2400 | [-5.4, -1.5] |
| model_vs_simple_baseline | mean__random__k1 | guided__char24__k1__fact_law_cases | 50 | -3.4600 | [-5.640499999999999, -1.76] |
| model_vs_simple_baseline | mean__random__k1 | guided__char24__k2__fact_cases | 50 | -3.5000 | [-5.78, -1.7795000000000074] |
| model_vs_simple_baseline | mean__random__k1 | guided__char24__k2__fact_law_cases | 50 | -3.4000 | [-5.7, -1.78] |
| model_vs_simple_baseline | mean__random__k1 | guided__fact_law | 50 | -2.5400 | [-5.1205, -0.35950000000000726] |
| model_vs_simple_baseline | mean__random__k1 | guided__fact_only | 50 | -2.6400 | [-5.16, -0.54] |
| model_vs_simple_baseline | mean__random__k1 | guided__random__k1__fact_cases | 50 | -2.6400 | [-4.92, -0.82] |
| model_vs_simple_baseline | mean__random__k1 | guided__random__k1__fact_law_cases | 50 | -3.0600 | [-5.34, -1.32] |
| model_vs_simple_baseline | mean__random__k1 | guided__random__k2__fact_cases | 50 | -3.5600 | [-5.92, -1.66] |
| model_vs_simple_baseline | mean__random__k1 | guided__random__k2__fact_law_cases | 50 | -3.1800 | [-5.5, -1.34] |
| model_vs_simple_baseline | mean__random__k1 | guided__stored__k1__fact_cases | 50 | -3.0000 | [-5.26, -1.2595000000000074] |
| model_vs_simple_baseline | mean__random__k1 | guided__stored__k1__fact_law_cases | 50 | -3.0200 | [-5.2, -1.3] |
| model_vs_simple_baseline | mean__random__k1 | guided__stored__k2__fact_cases | 50 | -3.4400 | [-5.7005, -1.68] |
| model_vs_simple_baseline | mean__random__k1 | guided__stored__k2__fact_law_cases | 50 | -3.2000 | [-5.44, -1.5395000000000074] |
| model_vs_simple_baseline | mean__random__k2 | base__char24__k1__fact_cases | 50 | -4.0300 | [-6.730250000000001, -1.89] |
| model_vs_simple_baseline | mean__random__k2 | base__char24__k1__fact_law_cases | 50 | -4.1900 | [-7.0, -2.01] |
| model_vs_simple_baseline | mean__random__k2 | base__char24__k2__fact_cases | 50 | -3.7300 | [-6.430499999999999, -1.49] |
| model_vs_simple_baseline | mean__random__k2 | base__char24__k2__fact_law_cases | 50 | -4.0900 | [-6.75, -2.04] |
| model_vs_simple_baseline | mean__random__k2 | base__fact_law | 50 | -3.3500 | [-6.100499999999999, -1.1] |
| model_vs_simple_baseline | mean__random__k2 | base__fact_only | 50 | -3.5300 | [-6.30025, -1.34] |
| model_vs_simple_baseline | mean__random__k2 | base__random__k1__fact_cases | 50 | -3.7700 | [-6.34, -1.81] |
| model_vs_simple_baseline | mean__random__k2 | base__random__k1__fact_law_cases | 50 | -3.6300 | [-6.22, -1.52] |
| model_vs_simple_baseline | mean__random__k2 | base__random__k2__fact_cases | 50 | -3.7500 | [-6.32, -1.59] |
| model_vs_simple_baseline | mean__random__k2 | base__random__k2__fact_law_cases | 50 | -3.9700 | [-6.52, -1.97] |
| model_vs_simple_baseline | mean__random__k2 | base__stored__k1__fact_cases | 50 | -3.8500 | [-6.68025, -1.74] |
| model_vs_simple_baseline | mean__random__k2 | base__stored__k1__fact_law_cases | 50 | -3.7500 | [-6.570250000000001, -1.4897500000000037] |
| model_vs_simple_baseline | mean__random__k2 | base__stored__k2__fact_cases | 50 | -3.8500 | [-6.54025, -1.7897500000000037] |
| model_vs_simple_baseline | mean__random__k2 | base__stored__k2__fact_law_cases | 50 | -4.1900 | [-6.91, -2.139750000000004] |
| model_vs_simple_baseline | mean__random__k2 | guided__char24__k1__fact_cases | 50 | -3.7100 | [-6.230250000000001, -1.71] |
| model_vs_simple_baseline | mean__random__k2 | guided__char24__k1__fact_law_cases | 50 | -3.9300 | [-6.4205, -1.9197500000000036] |
| model_vs_simple_baseline | mean__random__k2 | guided__char24__k2__fact_cases | 50 | -3.9700 | [-6.5805, -1.8697500000000038] |
| model_vs_simple_baseline | mean__random__k2 | guided__char24__k2__fact_law_cases | 50 | -3.8700 | [-6.43, -1.79] |
| model_vs_simple_baseline | mean__random__k2 | guided__fact_law | 50 | -3.0100 | [-5.91, -0.39] |
| model_vs_simple_baseline | mean__random__k2 | guided__fact_only | 50 | -3.1100 | [-6.03, -0.52] |
| model_vs_simple_baseline | mean__random__k2 | guided__random__k1__fact_cases | 50 | -3.1100 | [-5.61, -1.06] |
| model_vs_simple_baseline | mean__random__k2 | guided__random__k1__fact_law_cases | 50 | -3.5300 | [-6.08, -1.5] |
| model_vs_simple_baseline | mean__random__k2 | guided__random__k2__fact_cases | 50 | -4.0300 | [-6.58025, -2.0197500000000037] |
| model_vs_simple_baseline | mean__random__k2 | guided__random__k2__fact_law_cases | 50 | -3.6500 | [-6.150250000000001, -1.65] |
| model_vs_simple_baseline | mean__random__k2 | guided__stored__k1__fact_cases | 50 | -3.4700 | [-6.2402500000000005, -1.39] |
| model_vs_simple_baseline | mean__random__k2 | guided__stored__k1__fact_law_cases | 50 | -3.4900 | [-6.1, -1.4797500000000037] |
| model_vs_simple_baseline | mean__random__k2 | guided__stored__k2__fact_cases | 50 | -3.9100 | [-6.51025, -1.87] |
| model_vs_simple_baseline | mean__random__k2 | guided__stored__k2__fact_law_cases | 50 | -3.6700 | [-6.15, -1.66] |

小于2个共同有效案件不计算区间；多重比较为探索性，尚未校正。完整三个指标区间见 paired_bootstrap.json。
