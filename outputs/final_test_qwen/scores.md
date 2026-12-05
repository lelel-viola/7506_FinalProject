# Test 实验评分

案件 2000；条件 4；全组共同有效 1999。

| 条件 | 完成率 | 有效n | MAE(月) | ≤3月 | ≤6月 |
| --- | ---: | ---: | ---: | ---: | ---: |
| base__char24__k1__fact_cases | 100.0% | 2000 | 3.6190 | 0.6730 | 0.8920 |
| base__char24__k1__fact_law_cases | 100.0% | 2000 | 3.6125 | 0.6800 | 0.8860 |
| base__fact_law | 100.0% | 2000 | 3.8230 | 0.6550 | 0.8710 |
| base__fact_only | 100.0% | 1999 | 3.8069 | 0.6568 | 0.8734 |

各组与简单基线的统一比较使用所有组共同有效的案件。

| 简单基线 | 共同有效 n | MAE(月) | ≤3月 | ≤6月 |
| --- | ---: | ---: | ---: | ---: |
| pool_median | 1999 | 5.0415 | 0.6758 | 0.8429 |
| mean__char24__k1 | 1999 | 6.4417 | 0.5538 | 0.7494 |

## 配对比较

差值为 B−A：MAE 负值有利于 B；命中率正值有利于 B。以下n为该对方法共同有效数。

| 类型 | A | B | n | MAE差值 | 95%区间 |
| --- | --- | --- | ---: | ---: | --- |
| combined_vs_fact | base__fact_only | base__char24__k1__fact_law_cases | 1999 | -0.1926 | [-0.35921710855427713, -0.032016008004002] |
| law | base__fact_only | base__fact_law | 1999 | 0.0180 | [-0.08504252126063032, 0.12706353176588295] |
| add_reference_cases | base__fact_only | base__char24__k1__fact_cases | 1999 | -0.1861 | [-0.34469734867433716, -0.036005502751375866] |
| add_reference_cases | base__fact_law | base__char24__k1__fact_law_cases | 2000 | -0.2105 | [-0.4, -0.03048750000000018] |
| law | base__char24__k1__fact_cases | base__char24__k1__fact_law_cases | 2000 | -0.0065 | [-0.1375125, 0.12] |
| model_vs_simple_baseline | pool_median | base__char24__k1__fact_cases | 2000 | -1.4765 | [-1.8055, -1.1649625000000006] |
| model_vs_simple_baseline | pool_median | base__char24__k1__fact_law_cases | 2000 | -1.4830 | [-1.8265, -1.164437500000001] |
| model_vs_simple_baseline | pool_median | base__fact_law | 2000 | -1.2725 | [-1.6210125, -0.9349875000000002] |
| model_vs_simple_baseline | pool_median | base__fact_only | 1999 | -1.2346 | [-1.552288644322161, -0.9379439719859933] |
| model_vs_simple_baseline | mean__char24__k1 | base__char24__k1__fact_cases | 2000 | -2.8735 | [-3.2675, -2.4779875000000002] |
| model_vs_simple_baseline | mean__char24__k1 | base__char24__k1__fact_law_cases | 2000 | -2.8800 | [-3.2855, -2.4994875] |
| model_vs_simple_baseline | mean__char24__k1 | base__fact_law | 2000 | -2.6695 | [-3.073525, -2.2725] |
| model_vs_simple_baseline | mean__char24__k1 | base__fact_only | 1999 | -2.6348 | [-3.014544772386193, -2.2591295647823912] |

小于2个共同有效案件不计算区间；多重比较为探索性，尚未校正。完整三个指标区间见 paired_bootstrap.json。
