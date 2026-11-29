# 更大 dev 实验与配对 bootstrap

本轮新增 `dev_experiments.py` 和 `score_dev_experiments.py`，只读取 `outputs/expanded` 中的 dev、参考池、固定 TF-IDF 去重空间及报告，不读取 test，不重新准备案件数据。`pilot20.py` 原有 CLI 仍限制20条；新入口通过共享执行函数运行可配置规模，原80条成功结果保留。

## 实验计划

默认50条 dev，seed=42。先对全部dev按ID排序，生成固定随机排列，再取前n条；因此新入口的50/100/200条之间是嵌套样本。新入口的抽样算法与旧pilot20不完全相同，不声称50条必然包含旧20条；实际交集按请求内容核对。

默认比较：

- 提示词 `base`：与pilot20一致；`guided`：增加金额、次数、未遂、退赔、谅解、自首、前科的内部核对要求，禁止假设未说明情节，不输出推理过程。
- `stored`：复用现有字符3–5 gram检索的前两条匹配；`char24`：重新在同一个reference_pool的fact上拟合字符2–4 gram TF-IDF，最多120000特征，按余弦相似度排序。
- `random`：从同一参考池以独立、固定的每查询种子随机排序并筛选，作为随机few-shot对照，不按真实刑期选择。
- 每个有参考条件分别用1条、2条；1条严格是同条件2条列表的第一条，不是重新随机抽取。
- 每个条件分别不提供/提供查询真实法条编号；无参考的fact_only/fact_law在每版提示词下各保留一次，不随检索配置重复。

共 **2 × [2 + 3种参考方法 × 2种参考数量 × 2种法条条件] = 28个条件**。50条为1400个请求身份，100条2800个，200条5600个。实际新增调用数受旧成功请求复用、已完成进度和重试影响；不是每次都重新调用全部请求。

每个查询在所有条件里使用相同fact和case_id。两版提示词都是研究者定义的待验证方案，不能预先声称guided更好。

## 执行命令

```powershell
Set-Location 'C:\Users\76803\Desktop\7506_final'
$Python = 'C:\anaconda\envs\mp1\python.exe'

# 1. 本地测试：网络响应均为mock，不调用付费API
& $Python -m unittest -v test_dev_experiments test_pilot20

# 2. 准备50条方案（默认路径），不联网调用API
& $Python .\dev_experiments.py prepare --n 50 --output '.\outputs\dev50'
Get-Content '.\outputs\dev50\dry_run_report.json' -Encoding UTF8

# 3. 在同一终端设置Key；若已有可用环境变量则跳过
$secret = Read-Host '粘贴完整 DeepSeek API Key' -AsSecureString
$env:DEEPSEEK_API_KEY = [System.Net.NetworkCredential]::new('', $secret).Password

# 4. 先验证1个尚未完成的请求
& $Python .\dev_experiments.py run --output '.\outputs\dev50' --max-new 1 --retry-failed
if ($LASTEXITCODE -ne 0) { throw 'API验证失败，先检查响应记录' }

# 5. 确认预算后继续；1400是本计划的请求身份上限，成功项会跳过
& $Python .\dev_experiments.py run --output '.\outputs\dev50' --max-new 1400 --retry-failed

# 6. 离线评分与5000次配对bootstrap，不调用API
& $Python .\score_dev_experiments.py --output '.\outputs\dev50' --bootstrap 5000 --seed 42
```

可将第5步 `--max-new` 改为100分批运行，每批之后评分检查；不要因为部分组尚未完成就据此判定优劣。脚本仅凭请求数量不能精确估算费用，模型计价和实际token以服务方及响应usage为准。

### 缩小或扩大方案

先跑一种提示词、原检索、2条参考并加入随机对照：6个条件，50条共300个请求身份：

```powershell
& $Python .\dev_experiments.py prepare --n 50 --prompts base --retrievals stored --ks 2 --output '.\outputs\dev50_small'
& $Python .\dev_experiments.py run --output '.\outputs\dev50_small' --max-new 1 --retry-failed
# 第一条成功后再执行下一条命令
& $Python .\dev_experiments.py run --output '.\outputs\dev50_small' --max-new 300 --retry-failed
& $Python .\score_dev_experiments.py --output '.\outputs\dev50_small' --bootstrap 5000
```

新建200条完整方案：

```powershell
& $Python .\dev_experiments.py prepare --n 200 --output '.\outputs\dev200'
# 之后run/score的--output也必须使用outputs/dev200。
```

其他可配置项：`--model`、`--seed`、`--near-threshold`、`--min-similarity`、`--no-random`、`--no-reuse`。示例：`--near-threshold 0.85 --min-similarity 0.05`。阈值不能高于原数据准备的近重复阈值0.90；改变方案、提示词或模型需用新的空输出目录，已有计划只允许相同配置核对。

`stored`仅在原有两条匹配里应用阈值，过滤后不足时不会回填第三条；`char24`从参考池完整稀疏排名中继续寻找。两者的候选补齐策略差异应在结果中注意。匹配不足的实际数量和原因保存到references/retrieval_diagnostics，绝不复制案例。更换阈值时同时影响排除范围，因此不应将效果全归因于ngram变化。

## 复用和断点恢复

prepare默认检查 `outputs/pilot20` 的成功请求，仅当查询ID、模型及**完整payload哈希完全一致**时复制响应，且从原始响应重新解析并核对预测值。新记录带 `reused_from`，不改旧文件。该检查不会把不同提示词、不同参考数量或参考事实的预测混为一谈。

同一新方案中已成功的身份自动跳过；不同实验身份如果完整payload相同，也会复用已验证的成功原始响应，不重复调用，记录reused_from。因而这些条件之间不构成独立随机重复实验。dry-run提供unique_payloads和remaining_unique_payloads，便于评估实际新增请求规模。每次重试次数、原始响应、usage、状态均保存；评分汇总的本轮token用量不包含复用记录，也不代表服务方最终账单。

本次实际已生成50条×28条件=1400个身份、1180个独立payload，复用pilot成功响应至102个条件身份；具体剩余独立请求数见dry_run_report.json。旧记录可能复用到多个条件，因此102不代表旧pilot有102次成功。复用结果和未来新请求可能跨时间运行，模型别名对应的服务版本存在更新可能，应检查served_model与时间记录；需要同一时间重新生成时在新目录prepare加--no-reuse。

run复用pilot20已验证的超时、重试、原子记录及锁机制。失败项默认停止，确认后显式 `--retry-failed`；超时/崩溃的uncertain/in_flight需人工核对，不自动重发。Key只从环境变量读取。请求数量与模型从已生成manifest读取；run时修改prepare参数不会改变已冻结方案。

## 答案隔离与联网控制

查询检索输入仅fact，检索和随机对照不接收查询真实刑期。输入构造函数仅接收query的case_id/fact、被明确允许的真实法条编号及参考自身的事实/刑期，生成请求前检查字段白名单。测试通过修改查询的非输入标签，验证所有请求和参考选择保持不变。评分脚本独立读取dev_labels。

所有请求均不声明tools，执行前拒绝带工具的请求；响应出现tool_calls/server_tool_calls或非正常结束原因会被判为无效。当前没有启用联网搜索或网页读取。模型自身的预训练法律知识仍存在，也不能保证公开CAIL案件从未出现在其训练语料中；这是训练数据污染局限，不是调用时联网。

参考和查询必须低于固定原始去重空间的相似度阈值；检索方法还检查自身参考池TF-IDF空间，参考之间也做检查。随机对照使用固定原始去重空间进行排除。它不与检索参考按长度、金额等特征匹配，因此对照还可能受文本长度和案例类型影响；当前随机参考只用一个固定种子，不能代表所有随机选择的平均效果。

## 独立评分与置信区间

`score_dev_experiments.py`按ID读取真值，提供每组完成率、有效n、MAE（月）、误差≤3月和≤6月比例。另计算参考池刑期中位数、各方法及k的参考刑期均值基线，不取整。请求不足2条时基线使用实际匹配数，完整数量可在references中核对。

同时报告两种共同样本：

1. 全部实验条件共同有效集合，用于统一表格比较。
2. 每对方法共同有效集合，用于配对bootstrap，每个比较明确保存数量和case_id。某组缺失较多时，不能把不同配对集合上的差值拼成统一排名。

预定义比较涵盖真实法条开/关、加参考、1/2条、stored/char24、随机/检索以及base/guided；还比较模型与简单基线。除“加参考”本身涉及method与k变化外，消融配对只改变一个因子。

bootstrap以**案件**为重采样单位，有放回抽取同一组case_id，并同时计算两种方法的MAE及命中率差值。固定种子，默认5000次，报告百分位95%区间。差值定义为 **B−A**：MAE负值有利于B，命中率正值有利于B。少于2个共同有效案件不报告区间；零共同样本返回NA，不生成假分数。

这些区间仅反映当前案件抽样的不确定性，不覆盖模型多次生成的波动、不同随机参考种子的变异；多重比较为探索性，尚未校正。区间包含0时没有清晰的差异方向证据；不包含0也不等于已经消除了选择偏差或证明可推广到test。所有调参仅限dev，冻结配置后再另行实现/运行test。

## 产物

`outputs/dev50`中：manifest.json、case_ids.json、requests.jsonl、references.jsonl、retrieval_diagnostics.jsonl、dry_run_report.json、responses/；评分后新增scores.json、scores.md、failures.json、paired_bootstrap.json、case_errors.jsonl、baseline_predictions.json。case_errors含真值，只用于离线分析，严禁作为预测输入。

本轮仅生成计划、复用已有成功记录并做本地验证，没有发起新的付费API调用。新实验尚未完成的组显示0%/NA，不能当作已经得到更大dev实验结果。
