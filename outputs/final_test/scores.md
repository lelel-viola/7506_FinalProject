# Test 实验评分

案件 2000；条件 4；全组共同有效 2000。

| 条件 | 完成率 | 有效n | MAE(月) | ≤3月 | ≤6月 |
| --- | ---: | ---: | ---: | ---: | ---: |
| base__char24__k1__fact_cases | 100.0% | 2000 | 3.5220 | 0.7110 | 0.8870 |
| base__char24__k1__fact_law_cases | 100.0% | 2000 | 3.5465 | 0.7155 | 0.8895 |
| base__fact_law | 100.0% | 2000 | 3.7280 | 0.7065 | 0.8775 |
| base__fact_only | 100.0% | 2000 | 3.6715 | 0.7045 | 0.8805 |

各组与简单基线的统一比较使用所有组共同有效的案件。

| 简单基线 | 共同有效 n | MAE(月) | ≤3月 | ≤6月 |
| --- | ---: | ---: | ---: | ---: |
| pool_median | 2000 | 5.0955 | 0.6755 | 0.8425 |
| mean__char24__k1 | 2000 | 6.4925 | 0.5535 | 0.7490 |

## 配对比较

差值为 B−A：MAE 负值有利于 B；命中率正值有利于 B。以下n为该对方法共同有效数。

| 类型 | A | B | n | MAE差值 | 95%区间 |
| --- | --- | --- | ---: | ---: | --- |
| combined_vs_fact | base__fact_only | base__char24__k1__fact_law_cases | 2000 | -0.1250 | [-0.2775, 0.026] |
| law | base__fact_only | base__fact_law | 2000 | 0.0565 | [-0.051, 0.166] |
| add_reference_cases | base__fact_only | base__char24__k1__fact_cases | 2000 | -0.1495 | [-0.281, -0.013987500000000182] |
| add_reference_cases | base__fact_law | base__char24__k1__fact_law_cases | 2000 | -0.1815 | [-0.341, -0.02298750000000018] |
| law | base__char24__k1__fact_cases | base__char24__k1__fact_law_cases | 2000 | 0.0245 | [-0.0605, 0.112] |
| model_vs_simple_baseline | pool_median | base__char24__k1__fact_cases | 2000 | -1.5735 | [-1.8885, -1.2654875000000003] |
| model_vs_simple_baseline | pool_median | base__char24__k1__fact_law_cases | 2000 | -1.5490 | [-1.8710125, -1.2434625000000006] |
| model_vs_simple_baseline | pool_median | base__fact_law | 2000 | -1.3675 | [-1.7255375, -1.0144750000000002] |
| model_vs_simple_baseline | pool_median | base__fact_only | 2000 | -1.4240 | [-1.769525, -1.0969500000000008] |
| model_vs_simple_baseline | mean__char24__k1 | base__char24__k1__fact_cases | 2000 | -2.9705 | [-3.3535, -2.5914750000000004] |
| model_vs_simple_baseline | mean__char24__k1 | base__char24__k1__fact_law_cases | 2000 | -2.9460 | [-3.325025, -2.5814875] |
| model_vs_simple_baseline | mean__char24__k1 | base__fact_law | 2000 | -2.7645 | [-3.18, -2.3544875] |
| model_vs_simple_baseline | mean__char24__k1 | base__fact_only | 2000 | -2.8210 | [-3.2245125, -2.4259750000000007] |

小于2个共同有效案件不计算区间；多重比较为探索性，尚未校正。完整三个指标区间见 paired_bootstrap.json。
