"""Post-hoc analysis of saved predictions. No network or model calls."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import platform
import random
import re

import numpy as np
import scipy
from scipy.stats import spearmanr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

GROUPS = {
    'fact_only': 'base__fact_only', 'fact_law': 'base__fact_law',
    'fact_cases': 'base__char24__k1__fact_cases',
    'fact_law_cases': 'base__char24__k1__fact_law_cases',
}
LABELS = ['Facts', 'Facts + article IDs', 'Facts + case', 'Facts + article IDs + case']


def read_rows(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8').splitlines() if s.strip()]


def write_csv(path, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def interval(values, rng, repeats):
    values = np.asarray(values, dtype=float)
    means = np.concatenate([values[rng.integers(0, len(values), (min(128, repeats-i), len(values)))].mean(axis=1)
                            for i in range(0, repeats, 128)])
    return np.quantile(means, [.025, .975]).tolist()


def mention_cues(text):
    # Mentions are inspection aids, never established legal facts or absence labels.
    return {label: [text[max(0, m.start()-18):m.end()+28].replace('\n', ' ')
                    for m in list(re.finditer(pattern, text))[:3]]
            for label, pattern in {
                'money': r'(?:人民币|价值|现金)[^。；\n]{0,35}?元',
                'restitution': r'退赔|退还|退赃|返还|追回',
                'surrender': r'自首|投案', 'forgiveness': r'谅解',
                'history': r'前科|累犯|曾因|刑满释放',
                'frequency': r'多次|先后|[二三四五六七八九十\d]+次',
            }.items()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument('--output', type=Path)
    p.add_argument('--seed', type=int, default=42)
    p.add_argument('--bootstrap', type=int, default=5000)
    args = p.parse_args()
    if args.bootstrap < 100: p.error('At least 100 resamples required')
    root = args.root.resolve()
    out = args.output or root/'analysis'/'extended'
    out.mkdir(parents=True, exist_ok=True)
    paths = [root/'outputs/final_test'/name for name in ['case_errors.jsonl', 'references.jsonl', 'paired_bootstrap.json']]
    paths += [root/'outputs/expanded'/name for name in ['test_inputs.jsonl', 'reference_pool.jsonl']]
    errors = read_rows(paths[0])
    queries = {r['case_id']: r for r in read_rows(paths[3])}
    pool = {r['case_id']: r for r in read_rows(paths[4])}
    refs = {r['case_id']: r['references'][0] for r in read_rows(paths[1])
            if r['experiment'] == GROUPS['fact_cases']}
    assert len(errors) == len({r['case_id'] for r in errors}) == 2000
    rng = np.random.default_rng(args.seed)
    rows = []
    median = float(np.median([r['imprisonment'] for r in pool.values()]))
    for r in errors:
        ident = r['case_id']; ref = refs[ident]; history = pool[ref['reference_id']]
        row = {'case_id': ident, 'true_months': r['true_months'],
               'reference_id': ref['reference_id'], 'similarity': ref['similarity'],
               'reference_months': history['imprisonment'],
               'reference_truth_gap': abs(history['imprisonment']-r['true_months'])}
        for label, key in GROUPS.items():
            row[label+'_prediction'] = r['predictions'][key]
            row[label+'_error'] = r['absolute_errors'][key]
            assert row[label+'_error'] == abs(row[label+'_prediction']-row['true_months'])
        row['error_change'] = row['fact_cases_error']-row['fact_only_error']
        row['prediction_change'] = row['fact_cases_prediction']-row['fact_only_prediction']
        row['moved_closer_to_reference'] = abs(row['fact_cases_prediction']-row['reference_months']) < abs(row['fact_only_prediction']-row['reference_months'])
        row['pool_median_error'] = abs(median-row['true_months'])
        rows.append(row)
    write_csv(out/'joined_case_analysis.csv', rows)

    def summarize(subset, label):
        delta = [r['error_change'] for r in subset]
        lo, hi = interval(delta, rng, args.bootstrap)
        return {'group': label, 'n': len(subset),
                'fact_mae': float(np.mean([r['fact_only_error'] for r in subset])),
                'case_mae': float(np.mean([r['fact_cases_error'] for r in subset])),
                'delta_case_minus_fact': float(np.mean(delta)), 'ci95_low': lo, 'ci95_high': hi,
                'fact_over6_rate': float(np.mean([r['fact_only_error'] > 6 for r in subset])),
                'case_over6_rate': float(np.mean([r['fact_cases_error'] > 6 for r in subset]))}
    term = [summarize([r for r in rows if lo <= r['true_months'] <= hi], f'{lo}-{hi}')
            for lo, hi in [(1,6),(7,12),(13,36),(37,60),(61,120)]]
    write_csv(out/'term_groups_with_ci.csv', term)
    ordered = sorted(rows, key=lambda r: (r['similarity'], r['case_id']))
    quartiles = []
    for i in range(4):
        sub = ordered[i*500:(i+1)*500]
        item = summarize(sub, f'Q{i+1}')
        item.update(similarity_min=sub[0]['similarity'], similarity_max=sub[-1]['similarity'])
        quartiles.append(item)
    write_csv(out/'similarity_quartiles.csv', quartiles)
    correlations = {}
    for field in ['similarity', 'reference_truth_gap']:
        result = spearmanr([r[field] for r in rows], [r['error_change'] for r in rows])
        correlations[field] = {'spearman_rho': float(result.statistic), 'unadjusted_p': float(result.pvalue)}
    models = []
    for label, key in GROUPS.items():
        values = [r[label+'_error'] for r in rows]
        lo, hi = interval(values, rng, args.bootstrap)
        models.append({'group': label, 'mae': float(np.mean(values)), 'ci95_low': lo, 'ci95_high': hi,
                       'within3': float(np.mean(np.array(values) <= 3)), 'within6': float(np.mean(np.array(values) <= 6))})
    for label, field in [('pool_median', 'pool_median_error'), ('retrieved_sentence', 'reference_truth_gap')]:
        values = [r[field] for r in rows]
        lo, hi = interval(values, rng, args.bootstrap)
        models.append({'group': label, 'mae': float(np.mean(values)), 'ci95_low': lo, 'ci95_high': hi,
                       'within3': float(np.mean(np.array(values) <= 3)), 'within6': float(np.mean(np.array(values) <= 6))})
    write_csv(out/'main_results_with_baselines.csv', models)
    best = sorted(rows, key=lambda r:(r['error_change'],r['case_id']))[:10]
    worst = sorted(rows, key=lambda r:(-r['error_change'],r['case_id']))[:10]
    excluded = {r['case_id'] for r in best+worst}
    ordinary = random.Random(args.seed).sample(sorted([r for r in rows if r['case_id'] not in excluded], key=lambda r:r['case_id']), 10)
    reviews = []
    for category, cases in [('most_improved', best), ('most_worsened', worst), ('random_remaining', ordinary)]:
        for r in cases:
            qtext = queries[r['case_id']]['fact']; rtext = pool[r['reference_id']]['fact']
            reviews.append(dict(r, selection=category, query_fact=qtext, reference_fact=rtext,
                                query_mentions=mention_cues(qtext), reference_mentions=mention_cues(rtext)))
    (out/'case_review_30.json').write_text(json.dumps(reviews, ensure_ascii=False, indent=2), encoding='utf-8')
    review_text = ['# 30 条案件检查材料', '', '改善最多10条、退步最多10条，以及从其余1980条固定种子随机抽取10条。极端案例不是代表性样本；随机组也不能替代全量评估。关键词仅定位原文，不能判定情节成立、缺失或因果。', '']
    for i,r in enumerate(reviews,1):
        review_text += [f"## {i} {r['selection']} {r['case_id']}", '',
            f"真实刑期 {r['true_months']} 月；仅事实预测 {r['fact_only_prediction']} 月；加案例预测 {r['fact_cases_prediction']} 月；参考刑期 {r['reference_months']} 月；误差变化 {r['error_change']:+} 月；文本相似度 {r['similarity']:.4f}。", '',
            '### 查询原文', '', r['query_fact'], '', '### 参考原文', '', r['reference_fact'], '',
            '人工检查：金额及金额口径／次数／退赔／自首／前科／谅解；注意否定表达、证据清单与事实认定的区别。', '']
    (out/'case_review_30.md').write_text('\n'.join(review_text), encoding='utf-8')
    changed = [r for r in rows if r['prediction_change'] != 0]
    summary = {'analysis_type': 'post-hoc exploratory, no multiplicity correction', 'seed': args.seed,
        'bootstrap_repeats': args.bootstrap, 'n': len(rows), 'term_groups': term, 'similarity_quartiles': quartiles,
        'correlations': correlations, 'main_results': models,
        'counts': {name: sum(check(r['error_change']) for r in rows) for name,check in
                   [('improved',lambda x:x<0), ('worsened',lambda x:x>0), ('unchanged',lambda x:x==0)]},
        'prediction_changed_n': len(changed), 'changed_predictions_closer_to_reference_n': sum(r['moved_closer_to_reference'] for r in changed),
        'limitations': ['CIs condition on the saved model predictions; not repeated model generations.',
                       'Reference-truth gap uses test labels for retrospective analysis only.',
                       'Associations and closer predictions do not establish anchoring or causation.',
                       'Term groups are small at the upper tail; no claim of reliable subgroup degradation.',
                       'Keyword matches are text mentions, not legally adjudicated attributes.']}
    (out/'summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding='utf-8')
    (out/'provenance.json').write_text(json.dumps({'source_sha256': {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        'python': platform.python_version(), 'numpy': np.__version__, 'scipy': scipy.__version__,
        'matplotlib': matplotlib.__version__, 'paid_api_calls': 0}, indent=2), encoding='utf-8')
    report = ['# 盗窃案件刑期预测补充误差分析', '',
        '本分析使用组员已保存的2000条测试案件预测；没有新增模型预测。新增内容为事后探索性分析，不改变原冻结实验的主要比较。', '',
        '## 主要发现', '',
        '加入检索案例后，MAE从3.6715降至3.5220月，下降0.1495月（约4.1%）。398条案件误差降低，389条升高，1213条持平。原冻结主要比较为“事实＋法条编号＋案例”对“仅事实”，MAE差值−0.1250月，原95%区间[−0.2775, +0.0260]包含0。不能用补充分析替代主要比较。', '',
        '## 刑期分组', '',
        '|真实刑期（月）|n|仅事实MAE|加案例MAE|差值（月）|配对95%区间|',
        '|---|---:|---:|---:|---:|---|']
    for r in term:
        report.append(f"|{r['group']}|{r['n']}|{r['fact_mae']:.4f}|{r['case_mae']:.4f}|{r['delta_case_minus_fact']:+.4f}|[{r['ci95_low']:+.4f}, {r['ci95_high']:+.4f}]|")
    report += ['', '83.6%的测试案件真实刑期不超过12月。7–12月组的未经多重比较校正区间低于0；不能据此认定该组的收益显著大于其他组，组间差异需要交互检验。两个长刑期组仅41和15条，差值区间均跨0；目前只能报告点估计上升，不能断言稳定退化。', '',
        '![刑期分组](sentence_groups.png)', '', '## 检索相似度与误差变化', '',
        f"检索相似度与误差变化的Spearman相关系数为{correlations['similarity']['spearman_rho']:.4f}，未经校正p={correlations['similarity']['unadjusted_p']:.4f}。当前没有观察到文字相似度越高、误差改善越大的明确单调关系；这不证明所有形式的关联都不存在。", '',
        '|相似度四分位|n|相似度范围|MAE差值（月）|配对95%区间|',
        '|---|---:|---|---:|---|']
    for r in quartiles:
        report.append(f"|{r['group']}|{r['n']}|{r['similarity_min']:.4f}–{r['similarity_max']:.4f}|{r['delta_case_minus_fact']:+.4f}|[{r['ci95_low']:+.4f}, {r['ci95_high']:+.4f}]|")
    report += ['', '四分位按相似度及case_id排序后等量分组。仅计算当前正式检索配置char24的相似度，未重新检索或挑选参考。', '',
        '![检索相似度](retrieval_similarity.png)', '',
        f"参考刑期与查询真实刑期的绝对差，和加入案例后的误差变化相关：rho={correlations['reference_truth_gap']['spearman_rho']:.4f}。这是使用真实标签的回顾性诊断，且两个量都依赖真实刑期；不能视为独立机制证据，也不能用它选择预测参考。", '',
        f"加入参考后有{len(changed)}条预测值发生变化，其中{summary['changed_predictions_closer_to_reference_n']}条更接近参考刑期。该现象与参考影响预测相容，但不能证明模型发生锚定或确认因果机制。", '',
        '## 简单基线', '', '|方法|MAE（月）|误差≤3月|误差≤6月|', '|---|---:|---:|---:|']
    for r in models:
        report.append(f"|{r['group']}|{r['mae']:.4f}|{r['within3']:.2%}|{r['within6']:.2%}|")
    report += ['', '参考池中位数固定为7月。直接使用检索案例刑期的MAE高于四个模型组；已有结果显示模型输出并非全部直接照抄参考刑期。相似检索是否优于随机示例仍需要额外对照。主结果图为各方法边际区间，比较差异应看配对区间，不能靠边际区间是否重叠判断。', '',
        '![主结果](main_results.png)', '', '![逐案变化](case_changes.png)', '',
        '## 典型案件与检查范围', '',
        'case_review_30.md及对应JSON包含改善最多10条、退步最多10条及其余案件的固定种子随机10条，提供查询与参考完整原文和预测。人工阅读的5条案例见上级目录CASE_REVIEW_NOTES.md；其余25条已整理材料，尚未逐案人工判读。极端样本用于解释可能性，不用于估计发生率。', '',
        '## 可复现性与限制', '',
        f'固定seed={args.seed}，每个分析区间使用{args.bootstrap}次案件级配对bootstrap；重采样相同案件的两种误差。分组和相关分析均为事后探索，多重比较未校正；区间只反映固定预测下的案件抽样波动。没有重新生成模型输出，不能衡量生成波动或模型版本变化。关键词线索不等于法律事实认定，原文未提及也不等于情节不存在。', '',
        '运行：`python analysis/extend_analysis.py`。依赖见requirements-analysis.txt；精确运行环境及输入文件哈希见provenance.json。输出CSV可供报告制表，PNG用于预览，PDF用于论文插图。原始结果文件保持不变。', '',
        '## 报告可用结论', '',
        '在本次筛选的盗窃案件及固定DeepSeek预测上，一条检索案例带来小幅总体误差改善；效果并非覆盖全部案件，且未观察到检索文本相似度与收益之间的明确单调关系。长刑期案件误差较大，但样本量不足以支持稳定的分组效果判断。真实法条编号的增量收益证据较弱；本实验未测试法条正文。未来可用随机参考对照、多个随机种子或第二模型检验结果的解释与推广性。', '']
    (out/'ANALYSIS_REPORT.md').write_text('\n'.join(report), encoding='utf-8')
    plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False})
    def savefig(name):
        plt.savefig(out/(name+'.png'), dpi=180, bbox_inches='tight')
        plt.savefig(out/(name+'.pdf'), bbox_inches='tight'); plt.close()
    fig, ax = plt.subplots(figsize=(9,4.5))
    labels = LABELS+['Pool median', 'Retrieved case sentence']
    y = np.arange(len(models)); mae = np.array([r['mae'] for r in models])
    ax.barh(y,mae,color=['#527d9e']*4+['#a6a6a6']*2)
    ax.errorbar(mae,y,xerr=[mae-[r['ci95_low'] for r in models], np.array([r['ci95_high'] for r in models])-mae], fmt='none',color='black',capsize=3)
    ax.set_yticks(y,labels); ax.invert_yaxis(); ax.set_xlabel('MAE (months); marginal 95% bootstrap CIs')
    ax.set_title('Saved test predictions and simple baselines (n=2000)'); savefig('main_results')
    fig, axes = plt.subplots(1,2,figsize=(11,4.2))
    x = np.arange(5)
    axes[0].plot(x,[r['fact_mae'] for r in term],'o-',label='Facts')
    axes[0].plot(x,[r['case_mae'] for r in term],'o-',label='Facts + case'); axes[0].legend()
    axes[0].set_ylabel('MAE (months)')
    delta = np.array([r['delta_case_minus_fact'] for r in term])
    axes[1].errorbar(x,delta,yerr=[delta-[r['ci95_low'] for r in term],np.array([r['ci95_high'] for r in term])-delta],fmt='o',capsize=4)
    axes[1].axhline(0,color='gray',linestyle='--'); axes[1].set_ylabel('MAE difference: case minus facts')
    for ax in axes: ax.set_xticks(x,[f"{r['group']}\nn={r['n']}" for r in term]); ax.set_xlabel('True sentence (months)')
    fig.suptitle('Post-hoc sentence groups; unadjusted paired 95% CIs'); fig.tight_layout(); savefig('sentence_groups')
    fig, ax = plt.subplots(figsize=(7,4.3))
    delta = np.array([r['delta_case_minus_fact'] for r in quartiles])
    ax.errorbar(range(4),delta,yerr=[delta-[r['ci95_low'] for r in quartiles],np.array([r['ci95_high'] for r in quartiles])-delta],fmt='o',capsize=4)
    ax.axhline(0,color='gray',linestyle='--'); ax.set_xticks(range(4),[r['group']+'\nn=500' for r in quartiles])
    ax.set_xlabel('Retrieval similarity quartile (low to high)'); ax.set_ylabel('MAE difference: case minus facts')
    ax.set_title('Post-hoc similarity analysis; paired 95% CIs'); savefig('retrieval_similarity')
    fig, ax = plt.subplots(figsize=(6,4))
    ax.bar(['Improved','Worsened','Unchanged'],summary['counts'].values(),color=['#4b9472','#bf6b60','#8c98a2'])
    for i,n in enumerate(summary['counts'].values()): ax.text(i,n+15,f'{n} ({n/20:.2f}%)',ha='center')
    ax.set_ylim(0,1400); ax.set_ylabel('Test cases'); ax.set_title('Per-case error changes after adding a reference'); savefig('case_changes')
    print(json.dumps({'counts':summary['counts'],'correlations':correlations,'term_groups':term,
                      'prediction_changed_n':len(changed), 'closer_n':summary['changed_predictions_closer_to_reference_n']},ensure_ascii=False,indent=2))


if __name__ == '__main__': main()
