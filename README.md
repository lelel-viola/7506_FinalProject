# DASE7506：案件事实、法条与相似案例对刑期预测的影响

## 1. 项目目标

本项目以 CAIL2018 中的**单一盗窃罪名案件**为研究对象，预测刑期月数，比较案件事实之外的法条编号和相似历史案例能否改善大语言模型的预测效果。当前样本刑期范围为 1–120 月。

四组实验使用同一批案件、同一模型和统一输出格式，仅改变提供的信息：

| 实验组 | 待预测案件信息 | 历史参考案例 |
| --- | --- | --- |
| `fact_only` | 仅 fact | 无 |
| `fact_law` | fact＋本案真实法条编号 | 无 |
| `fact_cases` | 仅 fact | 已检索的 2 条案例，其事实和真实刑期 |
| `fact_law_cases` | fact＋本案真实法条编号 | 同上 |

法条组使用的是**真实法条标签编号**，不是模型预测的法条，也没有提供法条正文。该实验衡量已知正确法条编号时的帮助。查询真实刑期不得进入任何组的提示词；参考案例可以展示其自身真实刑期。

目前已完成 20 条 dev 试跑、50 条 dev 对照实验和 2000 条独立 test 的正式评测。正式评测四组共获得 8000 个有效预测。

## 2. 基线与实验结果

### 2.1 基线定义

- **模型基线 `fact_only`**：仅向 DeepSeek 提供案件事实，比较增加法条或案例后的变化。
- **参考池刑期中位数**：使用参考池全部 6080 条案件的刑期中位数，本次为 **7 月**，对所有查询作同一预测。
- **两条参考刑期均值**：取每个查询已经匹配的两条参考案例刑期的算术平均值，不取整，不使用查询真实刑期来预测。

### 2.2 已完成的 20 条 dev 试跑

使用模型 `deepseek-flash`，按随机种子 **42** 从按 case_id 排序的 200 条 dev 中无放回抽取 20 条。四组使用相同案件，固定清单保存在 [case_ids.json](outputs/pilot20/case_ids.json)。

已完成全部 **80 个请求身份**，每组 20/20 成功，四组共同有效案件为 **20 条**；历史失败尝试另有保留，不计入成功请求数。输出严格校验为 `{"pred_months": 整数}`，取值 1–120。

| 实验 | 完成率 | MAE（月）↓ | 误差≤3月比例↑ | 误差≤6月比例↑ |
| --- | ---: | ---: | ---: | ---: |
| 仅事实 `fact_only` | 100% | 3.30 | 70% | 85% |
| 事实＋真实法条编号 `fact_law` | 100% | 3.40 | 70% | 85% |
| 事实＋相似案例 `fact_cases` | 100% | 3.60 | 65% | 85% |
| 事实＋真实法条编号＋案例 `fact_law_cases` | 100% | **2.80** | 70% | **90%** |
| 参考池刑期中位数 | 20/20 可计算 | 5.10 | 65% | 80% |
| 两条参考刑期均值 | 20/20 可计算 | 5.25 | 65% | 80% |

MAE 是预测与真实刑期之差的绝对值均值，单位为月，越低越好。两个命中率分别统计绝对误差不超过 3 月、6 月的比例，越高越好。

组合组在本次样本中 MAE 最低，相比仅事实组下降约 **15.2%**。单独加入法条编号或案例时，MAE 略有上升。四组模型的 MAE 均低于两个简单基线。这 20 条用于端到端调试和初步观察，每条案件占 5 个百分点。

原始结果见 [scores.json](outputs/pilot20/scores.json)、[scores.md](outputs/pilot20/scores.md)。评分由独立脚本读取真实标签并按 case_id 对齐；每组指标以有效预测为分母，组间比较严格使用四组共同有效案件并报告数量。失败/未完成项保存在 [failures.json](outputs/pilot20/failures.json)，当前为空。

### 2.3 50 条 dev 对照实验

使用 `deepseek-flash` 和随机种子 42，在同一批 50 条 dev 上比较原始提示词 `base`、加入量刑因素提示的 `guided`、真实法条编号、1 或 2 条参考，以及三种参考选择方式。`stored` 表示原字符 3–5 gram 检索，`char24` 表示字符 2–4 gram 检索，`random` 表示从同一参考池按固定种子选取。28 个条件均完成 **50/50**，共 **1400 个有效预测，未完成 0 个**。其中 1100 个来自本次实验的成功调用，102 个条件复用 pilot20 响应，198 个条件复用本轮内容相同的响应。50 条中包含 pilot20 的全部 20 条。

| 代表性条件（共同样本 n=50） | MAE（月）↓ | 误差≤3月↑ | 误差≤6月↑ |
| --- | ---: | ---: | ---: |
| `base` · 仅事实 | 3.62 | 70% | 82% |
| `base` · 事实＋真实法条 | 3.80 | 68% | 82% |
| `base` · 事实＋2 条 `stored` | 3.30 | 70% | 88% |
| `base` · 事实＋真实法条＋2 条 `stored` | **2.96** | 74% | **92%** |
| `base` · 事实＋真实法条＋1 条 `char24` | **2.96** | 74% | **92%** |
| `base` · 事实＋真实法条＋2 条 `random` | 3.18 | 74% | 90% |
| `guided` · 仅事实 | 4.04 | 70% | 84% |
| 参考池刑期中位数 | 5.02 | 64% | 80% |
| 2 条 `stored` 参考案例的刑期均值 | 6.20 | 60% | 70% |

以下差值均为 **B 的 MAE − A 的 MAE**，负值表示 B 的误差更低。每项在同样的 50 条案件上进行 5000 次配对 bootstrap，报告百分位 95% 置信区间。

| 比较（A → B） | MAE 差值（月） | 95% 置信区间（月） |
| --- | ---: | ---: |
| 参考池中位数 → `base` 仅事实 | −1.40 | [−2.88, −0.12] |
| `base` 仅事实 → 加真实法条 | +0.18 | [−0.58, +1.08] |
| `base` 仅事实 → 加真实法条和 2 条 `stored` | −0.66 | [−1.74, +0.24] |
| `base` 仅事实 → 加真实法条和 1 条 `char24` | −0.66 | [−1.74, +0.32] |
| `base` 仅事实 → `guided` 仅事实 | +0.42 | [−0.60, +1.62] |
| `base`＋真实法条＋1 条 `stored` → 2 条 `stored` | −0.44 | [−1.30, +0.40] |
| `base`＋真实法条＋1 条 `stored` → 1 条 `char24` | −0.44 | [−0.80, −0.14] |
| `base`＋真实法条＋2 条 `random` → 2 条 `stored` | −0.22 | [−0.94, +0.38] |

- **事实基线已有预测价值。** `base` 仅事实相对参考池中位数减少 1.40 月 MAE，配对区间低于 0。单独加入真实法条后，MAE 从 3.62 升至 3.80 月，区间包含 0。
- **组合条件的点估计最好。** 两种组合各降低 0.66 月 MAE，约 18.2%，误差≤6月的比例各提高 10 个百分点（5 条案件）。两项 MAE 差值的区间都包含 0。只看未参加 pilot20 的 30 条，两个组合仍分别低 0.77 月和 0.50 月（按表中 `stored`、`char24` 顺序），区间同样包含 0。
- **参考数量和检索方式的效果随条件变化。** 在 `base` 且提供真实法条时，1 条 `char24` 比 1 条 `stored` 的 MAE 低 0.44 月，其未校正区间低于 0。对 `stored` 增加第 2 条参考也降低了 0.44 月，但区间跨过 0。相同提示词和法条条件下，2 条检索参考与 2 条随机参考的配对 MAE 区间均包含 0。这批结果对检索优于随机示例的支持有限。
- **量刑因素提示的效果不一致。** 仅事实时 `guided` 的 MAE 比 `base` 高 0.42 月，区间包含 0。搭配 2 条随机参考且不提供法条时，`guided` 的点估计更低（3.12 对 3.40 月），区间也包含 0。

这些是 dev 探索性比较。置信区间未作多重比较校正，反映案件抽样的变异。它们不包含参考随机种子变化或模型重复生成的波动。表中两项组合与仅事实的比较、以及 30 条子集结果，均从逐案预测补算。完整指标、预定义配对和逐案预测见 [scores.md](outputs/dev50/scores.md)、[paired_bootstrap.json](outputs/dev50/paired_bootstrap.json) 和 [case_errors.jsonl](outputs/dev50/case_errors.jsonl)。

### 2.4 正式 test 结果

使用第 3.4 节冻结的 `deepseek-flash`、`base` 提示词和 1 条 `char24` 参考，在同一批 2000 条独立 test 案件上比较四组。每组完成率为 100%，全部 8000 个最终预测有效，返回的模型名和后端指纹与 dev 一致。一次越界预测按原请求重试后通过校验，原响应保留在该请求的尝试记录中。

| 条件（共同样本 n=2000） | MAE（月）↓ | 误差≤3月↑ | 误差≤6月↑ |
| --- | ---: | ---: | ---: |
| `fact_only` · 仅事实 | 3.6715 | 70.45% | 88.05% |
| `fact_law` · 事实＋真实法条编号 | 3.7280 | 70.65% | 87.75% |
| `fact_cases` · 事实＋1 条参考案例 | **3.5220** | 71.10% | 88.70% |
| `fact_law_cases` · 事实＋真实法条编号＋1 条参考案例 | 3.5465 | **71.55%** | **88.95%** |
| 参考池刑期中位数（7 月） | 5.0955 | 67.55% | 84.25% |
| 直接使用所检索案例的刑期 | 6.4925 | 55.35% | 74.90% |

下表报告冻结方案中的主要 MAE 对比和单因素比较。每项基于同样的 2000 条案件进行 5000 次配对 bootstrap。差值为 B − A，负值表示 B 的平均绝对误差更低。

| 比较（A → B） | MAE 差值（月） | 95% 置信区间（月） |
| --- | ---: | ---: |
| 仅事实 → 同时加真实法条编号和参考案例（主要对比） | −0.1250 | [−0.2775, +0.0260] |
| 仅事实 → 加真实法条编号 | +0.0565 | [−0.0510, +0.1660] |
| 仅事实 → 加参考案例 | −0.1495 | [−0.2810, −0.0140] |
| 事实＋真实法条编号 → 加参考案例 | −0.1815 | [−0.3410, −0.0230] |
| 事实＋参考案例 → 加真实法条编号 | +0.0245 | [−0.0605, +0.1120] |

- **加入一条参考案例带来了小幅 MAE 改善。** 事实加案例组 MAE 最低，比仅事实低 0.1495 月，约 4.1%。提供法条时再加入案例也使 MAE 降低 0.1815 月。两项未经多重比较校正的 95% 区间均低于 0。逐案看，仅事实组加入案例后有 398 条误差降低、389 条升高、1213 条持平，平均改善的幅度有限。
- **主要对比的区间包含 0。** 组合组比仅事实组低 0.1250 月 MAE，幅度小于 dev50 同配置观察到的 0.66 月。组合组的误差≤3 月、≤6 月比例分别提高 1.10 和 0.90 个百分点，对应配对区间分别为 [−0.65, +2.80] 和 [−0.15, +2.00] 个百分点。
- **真实法条编号的增量证据较弱。** 单独加入编号及在案例组上额外加入编号，MAE 点估计均略有上升，两项区间均包含 0。四个模型组的 MAE 均低于两个简单基线。仅事实组相对参考池中位数已低 1.4240 月，95% 区间为 [−1.7695, −1.0970] 月。

这些结论适用于筛选后的盗窃案件、当前模型和提示词。正式 test 检验的是添加一条检索参考相对不添加参考的效果。检索与随机参考的比较仅在 dev 上开展。完整指标、配对区间和逐案结果见 [scores.md](outputs/final_test/scores.md)、[paired_bootstrap.json](outputs/final_test/paired_bootstrap.json) 和 [case_errors.jsonl](outputs/final_test/case_errors.jsonl)。

## 3. 实现与运行指令

### 3.1 环境

本机复用已安装依赖的 mp1 环境。所有命令均为 Windows PowerShell，路径含空格时保留引号。

仓库通过 Git LFS 保存原始数据包 `CAIL2018_ALL_DATA.zip`。如果克隆后只取得数据包指针，在仓库目录运行 `git lfs install` 和 `git lfs pull` 即可取回压缩包。

```powershell
Set-Location 'C:\Users\76803\Desktop\7506_final'
$Python = 'C:\anaconda\envs\mp1\python.exe'
```

数据准备依赖 numpy、scipy、scikit-learn；API 试跑和评分只使用 Python 标准库。其他环境需要安装数据准备依赖时执行：

```powershell
python -m pip install -r '.\requirements.txt'
```

### 3.2 使用和检查现有数据

当前正式数据位于 `outputs\expanded`，日常实验直接使用，不需要重新准备：

```powershell
& $Python .\validate_cail.py '.\outputs\expanded'
& $Python -m unittest -v test_prepare_cail test_pilot20
```

单元测试中的 API 响应是 mock，不发起付费调用。

确需重新准备数据时，使用本地 `CAIL2018_ALL_DATA.zip`，指定**新的空目录**，避免覆盖已有结果：

```powershell
# smoke：dev 5、test 10、参考池最多100，每来源最多保留500个候选
.\prepare_expanded.ps1 -Smoke -Output '.\outputs\expanded_smoke_rerun'

# 正式规模：dev 200、test 2000、参考池最多6080
.\prepare_expanded.ps1 -Output '.\outputs\expanded_rerun'
& $Python .\validate_cail.py '.\outputs\expanded_rerun'
```

扩容入口显式选择 Large 和训练集派生 dev。直接调用 `prepare_cail.py` 的默认参数仍为原始 Small 模式；复现当前规模应使用 `prepare_expanded.ps1`。

### 3.3 20 条 API 调试

当前 `outputs\pilot20` 已完成试跑。以下为相同配置的复现/恢复步骤；已成功请求会自动跳过，不会重复发起预测。

```powershell
# 第一步：生成/核对20条固定清单和80个请求；不调用API
& $Python .\pilot20.py prepare --model 'deepseek-flash'
if ($LASTEXITCODE -ne 0) { throw 'Dry-run failed' }

# 第二步：在本地隐藏输入完整Key，不写入源码或命令历史
$secret = Read-Host '粘贴完整 DeepSeek API Key 后按回车' -AsSecureString
$env:DEEPSEEK_API_KEY = [System.Net.NetworkCredential]::new('', $secret).Password

# 第三步：先验证一次；失败时停止排查
& $Python .\pilot20.py run --retry-failed --max-new 1
if ($LASTEXITCODE -ne 0) { throw 'API verification failed; inspect saved response' }

# 第四步：继续剩余请求，成功项自动跳过
& $Python .\pilot20.py run --retry-failed --max-new 80

# 第五步：独立离线评分，不调用API
& $Python .\score_pilot20.py
Get-Content '.\outputs\pilot20\scores.md' -Encoding UTF8
```

Key 必须是完整内容，不是输入遮罩的星号，也不附带 `Bearer` 或引号。环境变量需设置在运行脚本的同一终端，不要将 Key 发到聊天或提交到代码仓库。

API 使用 `POST https://api.deepseek.com/chat/completions`，JSON 输出模式、temperature=0、关闭 thinking、max_tokens=128。模型名由 prepare 的 `--model` 配置并固定在 manifest 中。更换模型或提示词时，使用新输出目录，不能复用旧目录的成功结果。

脚本按 case_id、模型、实验组标识请求，并校验请求内容哈希。每笔调用前保存状态，完成后原子保存原始响应、解析结果、token 用量和状态。默认超时 60 秒，限流及部分服务器错误最多额外重试 2 次；已有失败项需显式 `--retry-failed`。超时或崩溃可能发生服务端已计费但客户端未收到结果的情况，标为 uncertain/in_flight 后停止，需核对后人工恢复，不自动重复提交。

连接/鉴权异常时，可在同一终端运行下列命令，仅查询模型列表，不生成预测，也不输出 Key 内容：

```powershell
& $Python .\diagnose_deepseek.py --compare
```

更详细的试跑步骤和恢复说明见 [pilot20 说明](outputs/pilot20/README.md)。

#### 使用 Qwen3.8-Flash 做对照实验

原有 DeepSeek 实验仍可使用上面的命令复现。千问使用独立的输出目录，沿用相同的案件、提示词、实验组和评分逻辑。模型 ID 为 `qwen3.8-flash`，使用[千问北京地域的 OpenAI 兼容接口](https://www.qianwenai.com/models/qwen3.8-flash#api-reference)。请使用对该接口有权限的 API Key。请求使用 JSON 输出和 `enable_thinking=false`，保持 `temperature=0` 和 128 tokens 的输出上限。

```powershell
# 生成计划，不调用 API
& $Python .\pilot20.py prepare --model qwen3.8-flash --output outputs/pilot20_qwen
if ($LASTEXITCODE -ne 0) { throw 'Qwen pilot prepare failed' }

# 在运行脚本的同一个终端内隐藏输入 Key
$secret = Read-Host '粘贴完整千问 API Key 后按回车' -AsSecureString
$env:DASHSCOPE_API_KEY = [System.Net.NetworkCredential]::new('', $secret).Password

# 先试一条付费请求，成功后再扩大范围
& $Python .\pilot20.py run --output outputs/pilot20_qwen --max-new 1
if ($LASTEXITCODE -ne 0) { throw 'Qwen pilot failed; inspect saved response' }
& $Python .\pilot20.py run --output outputs/pilot20_qwen --max-new 80
& $Python .\score_pilot20.py --output outputs/pilot20_qwen
```

如需排查连接或鉴权，可运行 `& $Python .\diagnose_deepseek.py --output outputs/pilot20_qwen`，脚本会按该目录计划查询千问的模型列表。

要跑 dev50 或正式 test，可继续使用下列命令。`prepare`、`estimate` 和评分均在本地执行。正式评测前，可用已完成的千问 dev50 用量按[千问公布的价格](https://www.qianwenai.com/models/qwen3.8-flash#pricing)估算费用。

```powershell
& $Python .\dev_experiments.py prepare --model qwen3.8-flash --output outputs/dev50_qwen --pilot outputs/pilot20_qwen
& $Python .\dev_experiments.py run --output outputs/dev50_qwen --max-new 1
# 查看 dev50_qwen/dry_run_report.json，按预算增大 --max-new，完成后评分
& $Python .\score_dev_experiments.py --output outputs/dev50_qwen

& $Python .\final_test.py prepare --model qwen3.8-flash --output outputs/final_test_qwen
# 此步骤需要千问 dev50 中与正式四组对应的成功响应
& $Python .\final_test.py estimate --dev outputs/dev50_qwen --output outputs/final_test_qwen
& $Python .\final_test.py run --output outputs/final_test_qwen --max-new 1
# 按预算增大 --max-new。成功项在续跑时自动跳过
& $Python .\score_final_test.py --output outputs/final_test_qwen
```

### 3.4 正式 test 配置与费用（DeepSeek）

正式评测保留 `deepseek-flash`、`base` 提示词和四组条件。dev50 的 1400 条原始响应均通过整数输出校验，返回模型名和后端指纹一致。官方目前将 `deepseek-flash` 对应到 DeepSeek-V4.1-Flash-1017。服务商可以更新该别名，正式响应会保存实际返回的模型名和后端指纹。请求保留 dev 的 JSON 输出配置，关闭 thinking，发送 `temperature=0`，最多输出 128 tokens。参见 [DeepSeek 官方模型说明](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/)。

两组案例条件统一从同一个 6080 条训练参考池选 **1 条 `char24` 参考**。检索仅使用案件事实，字符 2–4 gram TF-IDF 拟合于参考池，按余弦排序，排除精确重复以及在去重空间或检索空间中相似度达到 0.90 的结果。组合组在 dev 上与 2 条 `stored` 参考并列，MAE 为 2.96 月，误差≤3月和≤6月的比例分别为 74% 和 92%。1 条 `char24` 的组合组平均输入为 680.2 tokens，2 条 `stored` 为 887.7 tokens，相差约 23%。选择一条参考是基于开发集效果与请求长度作出的取舍。两个组合相对仅事实组的 MAE 差值区间均含 0，正式四组主要评估法条与案例输入的作用，随机参考对照的证据来自 dev50。

本地已生成正式计划，覆盖 2000 条 test 和 8000 个请求。每条 test 匹配到一条参考，两组案例条件共用同一条。计划保存提示词、模型、检索设置和数据哈希。法条条件只从标签投影真实法条编号，查询刑期供离线评分读取。计划见 [manifest.json](outputs/final_test/manifest.json)，离线检查见 [dry_run_report.json](outputs/final_test/dry_run_report.json)。

按 dev50 各条件实际用量与正式提示词长度估算，全部请求约用 **410.1 万输入 tokens、6.0 万输出 tokens**。人民币费用按 2026-11-29 核对的报价计算，假设每个请求正常完成一次。计费依据为 [DeepSeek 官方价格](https://api-docs.deepseek.com/zh-cn/quick_start/pricing/)。

| 费用场景 | 全部空闲时段 | 全部高峰时段 |
| --- | ---: | ---: |
| 缓存命中比例与 dev 相同 | ¥3.03 | ¥6.06 |
| 输入全部按缓存未命中计费 | ¥4.34 | ¥8.68 |
| 无缓存且每条输出都用满 128 tokens | ¥8.20 | ¥16.39 |

缓存比例、实际用量和重试会影响账单。第三行使用同一输入估算和输出上限，用于看费用对输出长度的敏感度。本次已保存的 API 用量合计为 **4,059,690 输入 tokens**（其中 1,233,024 缓存命中）和 **60,138 输出 tokens**。运行前估算与实际返回用量见 [cost_estimate.json](outputs/final_test/cost_estimate.json) 和 [scores.json](outputs/final_test/scores.json)。

正式运行逐条保存响应和用量，成功项在续跑时跳过。Windows 暂时拒绝替换文件时，脚本会短暂重试。若已收到完整响应却中断于保存，续跑会校验 `.json.tmp` 并恢复成功结果。单次超时为 60 秒。遇到 HTTP 429、500、502、503、504 时，自动退避重试最多两次。鉴权、余额、请求参数或响应校验失败会停止执行，明确失败的请求在原因核对后可加 `--retry-failed`。没有完整响应的中断项保留为结果不确定，待人工核对后恢复。评分报告完成率，对无效或缺失结果单独列项，并在共同有效的案件上计算配对差值及 95% 区间。

```powershell
# 已生成的计划可重复核对，估算同样在本地执行
& $Python .\final_test.py prepare
& $Python .\final_test.py estimate

# 准备开始正式付费评测时，在已设置 DEEPSEEK_API_KEY 的终端执行
# 首次运行验证第一条案件的四个正式请求，它们计入正式结果
& $Python .\final_test.py run --max-new 4
if ($LASTEXITCODE -ne 0) { throw '正式请求验证失败，请检查保存的响应' }

# 继续冻结计划
& $Python .\final_test.py run --max-new 8000
if ($LASTEXITCODE -eq 0) {
    & $Python .\score_final_test.py
}
```

正式预测和离线评分均已完成。评分文件保存在 `outputs/final_test`，其中 `failures.json` 为空，主要对比与其余指标见第 2.4 节。

### 3.5 文件结构

| 文件或目录 | 用途 |
| --- | --- |
| `prepare_cail.py`、`prepare_expanded.ps1` | 数据筛选、去重、划分和案例匹配 |
| `validate_cail.py`、`inspect_cail.py` | 数据回读验证、样例抽查 |
| `pilot20.py` | 20条dev固定抽样、四组请求构造、DeepSeek预测与恢复 |
| `score_pilot20.py` | 读取真实标签独立评分、计算两条简单基线 |
| `dev_experiments.py` | 可配置dev规模、两版提示词、1/2条参考、两种检索与随机对照 |
| `score_dev_experiments.py` | 更大dev独立评分、逐案误差、配对bootstrap置信区间 |
| `final_test.py`、`score_final_test.py` | 冻结正式 test 计划、估算费用、续跑和独立评分 |
| `DEV_EXPERIMENTS.md` | 更大dev实验设计、预算规模、运行与结果解读 |
| `diagnose_deepseek.py` | API地址、鉴权与模型列表诊断 |
| `test_prepare_cail.py`、`test_pilot20.py` | 数据处理和试跑逻辑测试 |
| `outputs/expanded` | 正式数据、参考匹配和数据审计报告 |
| `outputs/pilot20` | 20条清单、80个请求、逐条响应、评分和说明 |
| `outputs/final_test` | 正式配置、参考匹配、8000 个请求与响应、费用估算和独立评分 |
| `RUN_RESULTS.md` | 数据扩容过程与实测结果记录 |

## 4. 数据筛选、划分与泄漏控制

### 4.1 来源与规模

使用本地 CAIL2018 官方压缩包中的 Large `first_stage/train.json` 和 `first_stage/test.json`，不混合 Small 来源。Small 在相同条件下的可用案件无法满足扩容目标，因此切换到 Large。

Large 无官方 valid，本项目显式从官方 train 派生独立 dev，参考池从剩余训练候选中抽取；test 来自官方 test。**dev 不称为官方验证集**。

| 集合 | 数量 | 来源及用途 |
| --- | ---: | --- |
| dev | 200 | 官方train派生；提示词、检索和解析调试 |
| test | 2000 | 官方test；配置冻结后的最终评价 |
| reference_pool | 6080 | 官方train剩余候选；独立历史案例库 |

原始数据逐行流式读取。每来源扫描上限为 500000 行，固定种子 reservoir 抽样最多保留 10000 条合格候选：训练实际扫描 500000 行，有 202164 条合格；测试实际扫描完整 217016 行，有 30086 条合格。去重只在有界候选池上执行，最终抽样按 1–6、7–12、13–36、37–60、61–120 月区间保持大致比例，不复制样本。训练未全量扫描，不能声称是全量 Large 的均匀抽样。

### 4.2 筛选条件

1. fact 必须为有效非空字符串，原文长度为 100–3000 字符；超长直接排除，不截断。
2. accusation 规范化去重后恰好只有盗窃，兼容“盗窃”“盗窃罪”，并保留原始标签；多罪名案件排除。
3. criminals 必须存在，且列表内恰好一个有效被告姓名；缺失或多被告排除。
4. death_penalty 和 life_imprisonment 必须同时明确为 JSON false。
5. imprisonment 必须为有效有限数值且非布尔值，范围 1–120 月。
6. relevant_articles 必须为有效非空法条编号列表，允许多个编号，不编造正文。
7. 规则识别本案裁判结论：明显泄漏排除；历史判罚与本案判罚区分；不确定表述排除并输出待人工检查清单。

排除计数按首个失败原因记录。不会在样本不足时自动更换罪名或放宽条件。

### 4.3 去重、输入隔离与案例检索

为每案生成稳定 case_id，保留原始文件、ZIP成员及行号。fact 原文保留；NFKC 和去空白后的文本哈希用于精确去重。相同文本标签冲突整组排除；跨官方 train/test 的精确重复整组排除。

近重复检查采用字符 3–5 gram TF-IDF 和余弦相似度，最多 120000 特征、float32、稀疏分批计算，阈值为 0.90。先形成重复连通组再划分，同来源每组只留一例，跨官方来源组整组排除。最终确认三个集合 case_id、规范化文本哈希无交集，固定候选 TF-IDF 空间中无跨集合达到阈值的近重复边。

相似案例仅从 reference_pool 检索，每查询最多 2 条，dev/test 共用同一参考池和检索配置。查询检索输入只有 fact，不使用其真实刑期、法条或罪名，也不按真实刑期接近程度选择案例。再次排除查询与参考的重复，并检查两条参考之间的近重复。参考可被不同查询复用；不足时保留真实匹配数和原因。

`*_inputs.jsonl` 严格只有 case_id、fact；真实标签独立存于 `*_labels.jsonl`。`*_references.jsonl` 保存 reference_id、相似度和排序，参考本身保存在 `reference_pool.jsonl`。数据参数、数量与验证见 [data_report.json](outputs/expanded/data_report.json)，判罚表述审计见 `leakage_review.jsonl`，重复组审计见 `duplicate_audit.jsonl`。

数据准备与检索全部使用本地 CPU，不下载大模型或生成 embedding。模型调用由 `pilot20.py`、`dev_experiments.py` 和 `final_test.py` 的 `run` 阶段执行。请求不含搜索或网页工具，代码会拒绝含工具调用的返回结果。模型的预训练知识及公开数据潜在训练污染仍是局限。

### 4.4 方法局限

这些是研究操作性筛选条件。仅靠刑期字段无法严格排除全部拘役、缓刑等刑罚差异；单被告字段也不能排除共同犯罪背景。判罚表述识别及字符近重复检测不完备，未保留进候选池的记录也无法参加冲突检查。原始法条标注可能存在噪声，目前按原数据保留；字面相似度可能受到证据叙述模板影响，不能保证法律要素最相近。

## 5. 后续计划

### 5.1 在其他罪名上复验

优先检查 CAIL2018 中的单一**诈骗**和**故意伤害**案件。诈骗可以检验盗窃中观察到的效果能否扩展到另一类常涉及金额和退赔的案件，故意伤害则可检验参考案例能否帮助模型比较伤害后果等不同的量刑事实。先统计每种罪名筛选、去重后的可用样本与刑期分布，再从样本充足的一类开始。

复用 `prepare_cail.py --target`，从官方训练集分别派生各罪名的 dev 和参考池，从官方测试集抽取各自的独立 test。继续使用单被告、1–120 月等相同筛选条件，并检查新旧数据间的重复。将预测提示词中的罪名参数化。第一轮可每类先跑 50 条 dev，再按可用量预定独立 test 的规模，例如 500 条。冻结配置后沿用现有四组，在每个罪名内报告「加入案例前后」的 MAE 差值、配对区间和命中率。比较不同罪名时同时展示各自的刑期分布和仅事实基线。

### 5.2 检验相似案例是否优于随机示例

盗窃正式 test 已观察到加参考案例后的小幅改善。下一轮在新罪名的独立 test 上加入第五组「事实＋1 条随机参考案例」，与「仅事实」及「事实＋1 条检索参考案例」共同配对比较。随机组和检索组使用同一参考池、相同条数、提示词和近似的参考文本长度。随机候选的选择使用预先记录的种子，并排除重复和近重复。先在 dev 检查结果对随机种子的敏感性，再冻结正式方案。以「检索组 − 随机组」的 MAE 差值衡量相似度排序额外带来的收益。

### 5.3 逐案解释改善和退步

使用现有 2000 条盗窃 test 的逐案误差，先查看加入案例后改善最多、退步最多的各 10 条，再抽取一组误差持平的案件作对照。记录查询与参考在涉案金额、作案次数、退赔、自首、前科等事实上的异同，检查模型是否被参考刑期或文字相似但量刑情节不同的案件带偏。同时按预先确定的刑期区间报告样本数、MAE 和误差超过 6 月的比例，查看短刑期和长刑期案件的误差分布。样本少的区间同时写明数量，便于判断结果的稳定性。逐案数据见 [case_errors.jsonl](outputs/final_test/case_errors.jsonl)。

### 5.4 区分法条编号、正文和自动匹配

当前实验提供已知正确的法条编号。后续可在同一批 dev 案件上比较仅事实、加入真实法条编号、加入真实法条编号及经核对的适用版本正文三种输入，检查正文能否带来编号之外的收益。若继续做贴近实际使用的版本，再加入「仅由事实检索法条」一组，记录法条命中率和刑期预测误差，对照真实标签组衡量法条匹配错误造成的损失。

### 5.5 执行顺序与报告

先完成现有盗窃 test 的离线误差分析和候选罪名样本盘点，再选一个新罪名做 dev 试跑。优先验证「加入参考是否有益」和「检索是否优于随机」两项比较，在查看新 test 结果前确定主要指标、预测范围及失败处理规则。报告保留本次 2000 条盗窃 test 的主要对比，补充跨罪名复验的样本规模、配对区间和 token 用量。实验预算允许时，再用同一批 dev、同一提示词和参考做第二个模型的复验，衡量结论对模型选择的敏感性。
