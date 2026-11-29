# 20 条 dev 的 DeepSeek 端到端试跑

本目录专用于本次 20 条 dev 调试，不读取 test，不重新准备数据，不修改 `outputs/expanded`。Python 脚本只使用标准库，无需安装额外依赖。

## 当前实际状态

后续用户执行的两次请求均返回 HTTP 400，正文为 `Bad Request`，分别是首个案件的 fact_only 和 fact_law；目前无成功预测，具体根因尚未确认。以下缺 Key/零调用记录是最初交付时的历史状态。新增 `diagnose_deepseek.py` 仅 GET /models，不发起模型生成；在已设置 Key 的同一终端执行：

```powershell
& 'C:\anaconda\envs\mp1\python.exe' .\diagnose_deepseek.py
# 如果代理路径报错，再比较直连路径（仅影响此诊断，不改系统代理设置）
& 'C:\anaconda\envs\mp1\python.exe' .\diagnose_deepseek.py --no-proxy
```

本机检测到 localhost 代理，不能仅凭 400 判定 Key 或余额错误。诊断保存模型列表、HTTP 状态及有限响应头，不输出 Key。若配置模型不在 /models 列表中，应根据实际列表重新配置，不能先假定模型 ID 正确。

追加排查：两种代理设置均曾返回 400/text/plain；代理并未被确认是根因。助手进程不带 Key 直连 `/models` 与 `/v1/models`，均实际返回 401/application/json。新增 `diagnose_deepseek.py --compare`，在同一用户进程中分别做直连无鉴权/带鉴权 GET，对比路由和 Authorization 影响。带鉴权检查只展示 Key 长度、sk- 前缀是否存在、字符是否合法，不显示 Key。暂不执行预测请求。

现已修正失败恢复行为：再次 run 遇到失败记录会停止，不再跳到下一实验组；问题解决后需显式 `run --retry-failed --max-new 1` 重试第一条失败请求。成功后用 `run --retry-failed --max-new 80` 继续，已成功请求仍自动跳过。请求还会直接打印 HTTP 状态和错误正文，并保存用于排查的响应头；6 项本地测试通过。

- 已阅读根目录 README.md、RUN_RESULTS.md，并核实 dev 输入、标签、匹配和参考池结构。
- 已按 seed=42 从按 case_id 排序的 200 条 dev 中无放回抽取 20 条，四组相同。固定清单见 case_ids.json。
- 已生成并检查 requests.jsonl 的全部 80 个请求，dry_run_report.json 为通过。
- 已通过 5 项测试，包括严格 JSON、查询标签白名单、缺 Key 不联网、成功请求断点跳过、评分误差边界；测试网络响应全部 mock，未产生费用。
- 已执行 `run --max-new 1`，但当前进程中 DEEPSEEK_API_KEY 缺失，停在第一笔 HTTP 调用之前，实际 API 调用数为 0，见 run_status.json。
- 已运行独立评分脚本；模型四组完成率均为 0%，共同有效数 0，MAE/命中率为 NA。未伪造模型预测。两条离线基线已计算：参考池中位数 MAE=5.10 月，两参考刑期均值 MAE=5.25 月；两者 ≤3 月比例 65%，≤6 月比例 80%。

## 按顺序运行（Windows PowerShell）

```powershell
Set-Location 'C:\Users\76803\Desktop\7506_final'
$Python = 'C:\anaconda\envs\mp1\python.exe'

# 第 1 步：不联网；已执行，可重复验证，配置不一致时拒绝覆盖。
& $Python .\pilot20.py prepare --model 'deepseek-flash'
if ($LASTEXITCODE -ne 0) { throw 'Dry-run failed' }

# 第 2 步：在本地交互输入 Key，隐藏输入且不把 Key 写入命令历史或文件。
# 如果已在当前 PowerShell 配置 DEEPSEEK_API_KEY，可跳过这行。
$env:DEEPSEEK_API_KEY = [System.Net.NetworkCredential]::new('', (Read-Host 'DeepSeek API Key' -AsSecureString)).Password

# 第 3 步：先验证 1 次。成功记录会在下一步自动跳过。
& $Python .\pilot20.py run --max-new 1
if ($LASTEXITCODE -ne 0) { throw 'First API verification failed; inspect outputs\pilot20\run_status.json and responses' }

# 第 4 步：继续剩余请求；总共只允许本目录固定的 80 个请求身份。
& $Python .\pilot20.py run --max-new 80

# 第 5 步：离线评分。即使网络中断，也可运行以查看部分进度与失败项。
& $Python .\score_pilot20.py
```

不用把 Key 发到聊天中。环境变量只对当前进程及子进程生效；在另一个终端设置后，此处已启动的进程未必能看到，需要重新启动相应终端/应用。Key 不写入 manifest、请求或响应日志。

## 四组输入与答案隔离

| 组名 | 查询资料 | 参考案例 |
| --- | --- | --- |
| fact_only | case_id、fact | 无 |
| fact_law | case_id、fact、真实法条编号 | 无 |
| fact_cases | case_id、fact | 已匹配的 2 条参考的事实、真实刑期及 ID |
| fact_law_cases | case_id、fact、真实法条编号 | 同上 |

法条组明确使用本案真实法条标签，字段为 oracle_relevant_articles，不是模型预测的法条，也没有提供法条正文。输入构造仅将标签投影为法条编号；查询真实刑期不传给提示词构造函数。dry-run 对 80 个请求检查查询字段白名单，并测试任意修改查询非输入标签不改变请求。参考案例的真实刑期可以出现在提示词中，不能用“提示词里不得出现任何月份数字”的错误规则检查泄漏。原始 fact 不截断、不改写。

模型返回要求严格为 `{"pred_months": 整数}`，范围 1–120；拒绝布尔值、小数、重复 JSON 键、额外字段、空内容及截断响应。无自动裁剪、四舍五入或利用真实刑期修正输出。

## API、配置与恢复

2026-11-29 核对的官方文档：

- [首次调用与模型名](https://api-docs.deepseek.com/)：`POST https://api.deepseek.com/chat/completions`，Bearer 环境变量 Key；当前文档列出 deepseek-flash、deepseek-v4-pro。
- [Chat Completions / JSON Output](https://api-docs.deepseek.com/api/create-chat-completion/)：使用 `response_format={"type":"json_object"}`，提示词明确要求 JSON。JSON 模式不等于字段 schema 校验，所以程序仍严格校验输出。关闭 thinking，temperature=0，max_tokens=128，不使用流式或工具。
- [错误码](https://api-docs.deepseek.com/quick_start/error_codes/)：401 鉴权失败、402 余额不足立即停止；429、500、502、503、504 最多额外重试 2 次并退避。可用 `--timeout 60 --retries 2` 调整，重试上限 5。

模型由 prepare 的 `--model` 配置并固定在 manifest；run 使用 manifest 的模型，不能悄悄改变同目录已付费实验。需要另一模型时，prepare/run/score 都显式传同一个新的 `--output` 目录。默认本次只使用 outputs/pilot20。

每个请求用 case_id、模型、实验组生成身份，且检查 payload 哈希。已成功请求自动跳过；失败请求默认停止，确认后可以 `run --retry-failed --max-new 80`。每笔调用前原子保存 in_flight，完成后保存原始 HTTP 响应、usage、served_model、状态和严格解析结果；每次重试都有独立 attempt 记录。

请求超时/网络断连或崩溃时，服务端可能已处理并计费，不能保证“恰好一次”。因此这类记录标为 uncertain/in_flight 并停止，不自动重发，需先人工核对。只有明确允许再次付费时，手动归档对应记录后才能重试。不要删除成功响应记录。runner.lock 防止同时运行两份脚本；异常退出遗留 lock 时，先确认没有运行中的进程，再手动移除锁。

## 文件与评分

- manifest.json：种子、20 个 ID、模型、配置、来源路径及 SHA-256；requests.jsonl 是可直接审核的 80 个请求，不含查询真实刑期。
- dry_run_report.json：输入与答案隔离、同案件、原始文件哈希不变等检查。
- responses/*.json：实际 HTTP 请求逐条原子保存，含原始响应及 token 用量；缺 Key 时不会生成假响应。
- run_status.json：本次运行的阻塞原因/最近请求状态。
- scores.json、scores.md：每组成功数/20、完成率、有效样本 MAE（月）、误差≤3/≤6比例；共同有效案件的同类指标和 ID 单独保存。分母为 0 时指标为 null/NA。
- failures.json：未请求、失败、无效或不确定项目逐项列出。
- baseline_predictions.json：参考池全部 6080 条刑期中位数，以及每个查询现有两条参考刑期的算术均值。不取整，不使用查询真实刑期来预测。

评分脚本独立读取 dev_labels 并按 case_id 对齐。组间比较严格限于四组共同有效案件；两个基线同时报告全部 20 条和共同有效子集，避免比较样本不一致。当前模型指标尚不可用，离线基线分数不代表模型效果。
