# 四倍扩容：实际运行结果

已使用本地 mp1 Python 环境完成扩容、完整运行和独立验证。新正式数据位于 `outputs/expanded`，原始 ZIP 保留；旧的 `outputs/final`、`outputs/final_smoke`、`outputs/expected_failure`、`outputs/insufficient_diagnostic` 均已删除。新增 smoke 结果保留在 `outputs/large_smoke`。

## 新旧规模

| 集合 | 旧版 | 本次实际 | 倍数 |
| --- | ---: | ---: | ---: |
| dev | 50 | 200 | 4 |
| test | 500 | 2000 | 4 |
| reference_pool | 1520 | 6080 | 4 |
| 总案件数 | 2070 | 8280 | 4 |

全部 2200 个查询均返回 2 条合格参考，共 4400 个匹配关系；匹配不足为 0。参考案例可以被不同查询复用，因此匹配关系数不计入独立案件总数。

## 数据来源调整

对现有 Small 完整训练文件进行了额外流式检查，相同筛选下仅 1611 条合格记录，原 Small 测试去重后只有 1269 条，无法达到四倍目标。因此显式改用现有压缩包内的 Large：

- 官方 train：`final_all_data/first_stage/train.json`。
- 官方 test：`final_all_data/first_stage/test.json`。
- Large 无官方 valid，本次显式启用 `--dev-from-train`，从官方 train 中按刑期比例派生独立 dev；参考池仅从剩余训练候选中抽取。

派生 dev 不称为官方验证集。没有混合 Small 与 Large 的案件来源，也没有把官方 test 分给参考池。

| 来源 | 扫描行数 | 扫描范围内筛选合格 | reservoir 保留 | 去重后可用 |
| --- | ---: | ---: | ---: | ---: |
| Large train | 500000（达到上限） | 202164 | 10000 | 9937 |
| Large test | 217016（完整读到末尾） | 30086 | 10000 | 9936 |

固定 seed=42，每来源最多 500000 行、10000 个候选。训练集并非全量扫描；只在扫描范围内做 reservoir 抽样，不声称是整个原始 Large 的均匀抽样。

罪名仍为单一盗窃、单被告，刑期仍为 1–120 月，fact 原文仍为 100–3000 字符。死刑/无期、法条有效性、判罚表述隔离等筛选均未放宽。去重仍为字符 3–5 gram TF-IDF、最多 120000 特征、阈值 0.90。

## 去重与刑期分布

候选总计 20000 条，精确重复删除 26 条，跨官方来源的精确重复整组排除 64 条；本次候选内未发现相同文本标签冲突。随后近重复组删除同来源冗余 9 条，跨官方来源近重复组排除 28 条，共剩 19873 个可用候选。所有分组均在 dev/test/reference_pool 抽样前完成。

| 集合 | 1–6 月 | 7–12 月 | 13–36 月 | 37–60 月 | 61–120 月 |
| --- | ---: | ---: | ---: | ---: | ---: |
| dev | 89 | 79 | 26 | 4 | 2 |
| test | 889 | 783 | 272 | 41 | 15 |
| reference_pool | 2721 | 2409 | 780 | 122 | 48 |

## 运行与验证

6 项针对性测试全部通过，新增测试验证 train 派生 dev 与训练参考池互斥。Large smoke 使用正式的 10000 候选上限，生成 5/10/100 条并通过独立验证，实测 153.67 秒。正式扩容通过 `prepare_expanded.ps1` 实际运行，实测 **257.07 秒**，其中去重约 127.62 秒、检索约 44.86 秒、最终内置检查约 21.27 秒。独立回读验证在此计时之外。

正式结果同时通过脚本内置验证及 `validate_cail.py` 独立回读：

- 所有 case_id 唯一，三个集合 ID 和规范化 fact 哈希交集为 0。
- 在保存的固定 TF-IDF 空间中，跨集合达到 0.90 阈值的近重复边为 0。
- inputs 严格只有 case_id/fact，labels 按 ID 对齐并独立保存。
- 参考匹配全部指向 reference_pool，每查询最多 2 条。
- `inspect_cail.py` 已逐文件读取全部 JSON/JSONL，保存 `sample_review.json` 和 `inspection_log.txt`。

抽查前两条 dev 和第一条 test 及其 6 条参考案例。第一条 dev 为多次撬砸汽车玻璃盗窃，首条参考也涉及破坏车窗窃财；另两条查询为市场扒窃、店内盗取现金。抽查相似度约 0.143–0.177，部分参考主要匹配证据叙述模板，检索质量仍需要在 dev 上调参，不能视为法律要素最接近的保证。检索不读取查询真实刑期、法条或罪名标签。

判罚表述待人工检查、重复组排除明细、逐来源首个失败原因计数均在 `outputs/expanded` 内保留，详细计数以 `data_report.json` 为准。原有方法局限继续适用：无法仅靠刑期字段严格排除全部拘役、缓刑等差异；字符近重复和判罚识别不完备；冲突检查只覆盖有界候选池。

## 复现与位置

```powershell
Set-Location 'C:\Users\76803\Desktop\7506_final'
.\prepare_expanded.ps1 -Output '.\outputs\expanded_rerun'
& 'C:\anaconda\envs\mp1\python.exe' .\validate_cail.py '.\outputs\expanded_rerun'
& 'C:\anaconda\envs\mp1\python.exe' .\inspect_cail.py '.\outputs\expanded_rerun'
```

输出目录必须为空。`prepare_expanded.ps1 -Smoke` 提供后续快速检查选项，每来源候选上限降为 500；本次完整 smoke 为更严格的 10000 候选版本。

实际正式路径：`C:\Users\76803\Desktop\7506_final\outputs\expanded`。主要文件名沿用 `dev_inputs.jsonl`、`dev_labels.jsonl`、`test_inputs.jsonl`、`test_labels.jsonl`、`reference_pool.jsonl`、`dev_references.jsonl`、`test_references.jsonl` 和 `data_report.json`。

本次复用本地压缩包和 mp1，全部为 CPU 计算，没有付费 API、大模型下载或 embedding。
