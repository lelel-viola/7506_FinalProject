# 当前本地项目说明

整理日期：2026-12-02（香港时间）。

## 文件位置

| 内容 | 位置 |
| --- | --- |
| 项目要求 | `7506finalproject_requirement.docx` |
| 仓库说明及实验结果 | `README.md`、`RUN_RESULTS.md`、`DEV_EXPERIMENTS.md` |
| 代码与测试 | 当前目录中的 Python 文件 |
| 原始实验输出、请求和模型响应 | `outputs/` |
| 之前的本地离线复现报告 | `analysis/DASE7506_Local_Reproduction_Analysis.md` |
| 按刑期分组的误差统计 | `analysis/term_group_analysis.csv` |
| 2000 条测试案件的逐案误差变化 | `analysis/per_case_changes.csv` |
| 人工检查候选案件 | `analysis/case_review_candidates.json` |
| 之前的测试、数据验证及离线评分日志 | `analysis/*.log` |
| 之前的本地分析打包文件 | `DASE7506_Local_Analysis_Package.zip` |
| 导入来源与完整性核对记录 | `LOCAL_IMPORT.json` |

## 代码来源

仓库：https://github.com/lelel-viola/7506_FinalProject

本次使用下载目录中已有的 `7506_FinalProject-main.zip`，将仓库内容直接放在当前目录，保留原有项目要求文件。之前的分析记录所记载的版本为 `aa5c5da77355b36250a46284abebd089c946a131`。当前网络无法连接 GitHub，因此没有确认远端是否出现更新，也没有导入 Git 历史。

已逐文件校验仓库压缩包的 9570 个文件，以及之前分析目录的 17 个文件，复制前后 SHA-256 一致。本次整理没有新增模型调用。

## macOS 上重新运行误差分析

在当前项目根目录执行以下命令，只读取保存的预测，不调用 API。使用新目录保留之前的分析结果：

```sh
python3 analysis/analyze_results.py . --output analysis_rerun
```

评分脚本现已支持搬迁后的数据路径，并保留原 manifest 及全部源数据哈希校验。推荐运行 `python reproduce_offline.py`，在临时目录重新评分并与保存结果核对；不会覆盖原结果或调用 API。也可给三个评分入口传入 `--data outputs/expanded`。环境设置见 README 顶部。之前临时运行目录里的路径符号链接和虚拟环境没有复制进来。

`CAIL2018_ALL_DATA.zip` 只有 134 字节，是 Git LFS 指针，尚未取得原始数据压缩包；现有筛选数据和实验结果保存在 `outputs/`，可用于离线分析。原始数据重新筛选需要先取得 LFS 对应的数据文件。
