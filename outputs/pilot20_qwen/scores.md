# Pilot20 评分结果

模型：qwen3.8-flash；四组共同有效案件：0/20。

| 实验 | 完成数 | 完成率 | 有效样本MAE(月) | ≤3月 | ≤6月 |
| --- | ---: | ---: | ---: | ---: | ---: |
| fact_only | 1/20 | 5% | 3.0000 | 1.0000 | 1.0000 |
| fact_law | 0/20 | 0% | NA | NA | NA |
| fact_cases | 0/20 | 0% | NA | NA | NA |
| fact_law_cases | 0/20 | 0% | NA | NA | NA |

组间比较使用 scores.json 中 common_valid 指标；没有共同有效案件时不作效果比较。

| 简单基线（全部20条） | MAE(月) | ≤3月 | ≤6月 |
| --- | ---: | ---: | ---: |
| reference_pool_median | 5.1000 | 0.6500 | 0.8000 |
| two_references_mean | 5.2500 | 0.6500 | 0.8000 |
