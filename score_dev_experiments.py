"""Independent dev scoring and exploratory paired-case percentile bootstrap."""
import argparse
from collections import Counter
from pathlib import Path
import statistics

import numpy as np

from pilot20 import file_hash, read_json, read_rows, save, sha
from score_pilot20 import metrics
from scoring_paths import resolve_data


def paired_bootstrap(a,b,truth,ids,repeats=5000,seed=42):
    """B minus A. Same case resamples for both methods and all three metrics."""
    n = len(ids)
    if n == 0:
        return {'n':0,'status':'no_common_valid_cases','metrics':None}
    ea = np.asarray([abs(a[i]-truth[i]) for i in ids],dtype=float)
    eb = np.asarray([abs(b[i]-truth[i]) for i in ids],dtype=float)
    differences = np.stack([eb-ea,(eb<=3).astype(float)-(ea<=3),
                             (eb<=6).astype(float)-(ea<=6)],axis=1)
    names = ('mae_months','within_3','within_6')
    point = differences.mean(axis=0)
    if n < 2:
        return {'n':n,'status':'too_few_cases_for_ci','metrics':{
            k:{'delta_b_minus_a':float(point[j]),'ci95':None} for j,k in enumerate(names)}}
    rng = np.random.default_rng(seed)
    boot = np.empty((repeats,3))
    for start in range(0,repeats,256):
        size = min(256,repeats-start)
        sampled = rng.integers(0,n,size=(size,n))
        boot[start:start+size] = differences[sampled].mean(axis=1)
    bounds = np.quantile(boot,[.025,.975],axis=0)
    return {'n':n,'status':'ok','bootstrap_repeats':repeats,'seed':seed,'metrics':{
        k:{'delta_b_minus_a':float(point[j]),'ci95':[float(bounds[0,j]),float(bounds[1,j])]} for j,k in enumerate(names)}}


def comparison_pairs(groups):
    """Predefined ablations: change only one factor per comparison."""
    result = []
    # Stable, meaningful A->B orientation regardless of JSON key order.
    methods = {'none':0,'random':1,'stored':2,'char24':3}
    entries = sorted(groups.items(),key=lambda item:(
        {'base':0,'guided':1}.get(item[1]['prompt'],2),methods[item[1]['method']],
        item[1]['k'],item[1]['law']))
    for ai,(a,ca) in enumerate(entries):
        for b,cb in entries[ai+1:]:
            different = {k for k in ca if ca[k] != cb[k]}
            if len(different)==1:
                kind = next(iter(different))
                result.append((kind,a,b))
            elif ca['prompt']==cb['prompt'] and ca['law']==cb['law'] and ca['method']=='none' and cb['k']>0:
                result.append(('add_reference_cases',a,b))
    return result


def score(output,repeats=5000,seed=42,*,split='dev',extra_comparisons=(),data=None):
    manifest = read_json(output/'manifest.json')
    expected_schema = {'dev':'dev-experiments-v1','test':'final-test-v1'}[split]
    if manifest.get('schema') != expected_schema:
        raise ValueError(f'Not a {split} experiment plan')
    data = resolve_data(manifest, output, data)
    requests = read_rows(output/'requests.jsonl')
    assert sha(requests)==manifest['requests_hash'] and len(requests)==manifest['request_count']
    ids,groups = manifest['case_ids'],manifest['groups']
    n = len(ids)
    assert len(set(ids))==n==manifest['sample_size']
    truth = {r['case_id']:r['imprisonment'] for r in read_rows(data/f'{split}_labels.jsonl')}
    pool = {r['case_id']:r for r in read_rows(data/'reference_pool.jsonl')}
    median = statistics.median(r['imprisonment'] for r in pool.values())
    baselines = {'pool_median':{i:median for i in ids}}
    for row in read_rows(output/'references.jsonl'):
        cfg = groups[row['experiment']]
        name = f"mean__{cfg['method']}__k{cfg['k']}"
        baselines.setdefault(name,{})
        if row['references']:
            baselines[name][row['case_id']] = statistics.mean(pool[r['reference_id']]['imprisonment'] for r in row['references'])
    predictions = {g:{} for g in groups}
    failures,reused = [],0
    token_usage = {}
    response_fingerprints = Counter()
    for item in requests:
        path = output/'responses'/(sha([item['case_id'],item['model'],item['experiment']])+'.json')
        record = read_json(path) if path.exists() else {'status':'not_requested'}
        if path.exists():
            assert record['request_hash']==item['request_hash']
        value = record.get('pred_months')
        if record['status']=='success' and type(value) is int and 1<=value<=120:
            predictions[item['experiment']][item['case_id']] = value
            if split == 'test':
                fingerprint = record['attempts'][-1].get('system_fingerprint')
                response_fingerprints[fingerprint or '(missing)'] += 1
        else:
            failures.append({'case_id':item['case_id'],'experiment':item['experiment'],'status':record['status']})
        if record.get('reused_from'):
            reused += 1
        else:
            for attempt in record.get('attempts',[]):
                for k,v in (attempt.get('usage') or {}).items():
                    if type(v) in (int,float):
                        token_usage[k] = token_usage.get(k,0)+v
    common = [i for i in ids if all(i in p for p in predictions.values())]
    report = {'model':manifest['model'],'sample_size':n,'condition_count':len(groups),
        'all_conditions_common_n':len(common),'all_conditions_common_ids':common,'groups':{},'baselines':{},
        'reused_successes':reused,'new_run_reported_token_usage':token_usage,
        'notes':['有效样本指标分母明确；未完成时不当作完整评价。',
                 '每个bootstrap比较使用该对方法共同有效案件；全组共同有效指标另报。',
                 '95%为案件配对百分位bootstrap区间，不包含API采样随机性或随机参考种子的变异。',
                 '多重比较属探索性，未作多重检验校正；不凭单个区间选出最终结论。']}
    for g,preds in predictions.items():
        report['groups'][g] = {'condition':groups[g],'completed':len(preds),'completion_rate':len(preds)/n,
            'valid_only':metrics(preds,truth,list(preds)),'all_conditions_common':metrics(preds,truth,common)}
    for name,preds in baselines.items():
        valid = [i for i in ids if i in preds]
        report['baselines'][name] = {'available_n':len(valid),'valid_only':metrics(preds,truth,valid),
                                    'all_conditions_common':metrics(preds,truth,[i for i in common if i in preds])}
    if split == 'test':
        report['backend_fingerprints'] = dict(response_fingerprints)
        report['dev_backend_fingerprint'] = manifest['config']['observed_dev_fingerprint']
    comparisons = []
    for kind,a,b in (*extra_comparisons,*comparison_pairs(groups)):
        pair_ids = [i for i in ids if i in predictions[a] and i in predictions[b]]
        result = paired_bootstrap(predictions[a],predictions[b],truth,pair_ids,repeats,
                                  int(sha([seed,a,b])[:8],16))
        comparisons.append({'kind':kind,'a':a,'b':b,'common_ids':pair_ids,**result})
    # Each model also compared with offline baselines on the same available cases.
    for a,baseline in baselines.items():
        for b,pred in predictions.items():
            pair_ids = [i for i in ids if i in baseline and i in pred]
            comparisons.append({'kind':'model_vs_simple_baseline','a':a,'b':b,'common_ids':pair_ids,
                **paired_bootstrap(baseline,pred,truth,pair_ids,repeats,int(sha([seed,a,b])[:8],16))})
    save(output/'scores.json',report)
    save(output/'failures.json',failures)
    save(output/'baseline_predictions.json',baselines)
    save(output/'paired_bootstrap.json',{'delta_definition':'B-A; MAE negative favors B; hit rate positive favors B',
        'confidence':.95,'resampling_unit':'case_id','repeats':repeats,'comparisons':comparisons})
    rows = []
    for i in ids:
        rows.append({'case_id':i,'true_months':truth[i],
            'predictions':{g:p.get(i) for g,p in predictions.items()},
            'absolute_errors':{g:abs(p[i]-truth[i]) if i in p else None for g,p in predictions.items()}})
    from pilot20 import encoded
    (output/'case_errors.jsonl').write_text(''.join(encoded(r)+'\n' for r in rows),encoding='utf-8')
    def f(value):
        return 'NA' if value is None else f'{value:.4f}'
    lines = [f'# {split.capitalize()} 实验评分','',f"案件 {n}；条件 {len(groups)}；全组共同有效 {len(common)}。",'',
        '| 条件 | 完成率 | 有效n | MAE(月) | ≤3月 | ≤6月 |','| --- | ---: | ---: | ---: | ---: | ---: |']
    for g,r in report['groups'].items():
        m = r['valid_only']
        lines.append(f"| {g} | {r['completion_rate']:.1%} | {m['n']} | {f(m['mae_months'])} | {f(m['within_3'])} | {f(m['within_6'])} |")
    if split == 'test':
        lines += ['', '各组与简单基线的统一比较使用所有组共同有效的案件。', '',
                  '| 简单基线 | 共同有效 n | MAE(月) | ≤3月 | ≤6月 |',
                  '| --- | ---: | ---: | ---: | ---: |']
        for name,r in report['baselines'].items():
            m = r['all_conditions_common']
            lines.append(f"| {name} | {m['n']} | {f(m['mae_months'])} | {f(m['within_3'])} | {f(m['within_6'])} |")
    lines += ['', '## 配对比较', '', '差值为 B−A：MAE 负值有利于 B；命中率正值有利于 B。以下n为该对方法共同有效数。', '',
              '| 类型 | A | B | n | MAE差值 | 95%区间 |','| --- | --- | --- | ---: | ---: | --- |']
    for c in comparisons:
        m = c['metrics']['mae_months'] if c['metrics'] else None
        lines.append(f"| {c['kind']} | {c['a']} | {c['b']} | {c['n']} | {f(m['delta_b_minus_a']) if m else 'NA'} | {m['ci95'] if m else 'NA'} |")
    lines += ['', '小于2个共同有效案件不计算区间；多重比较为探索性，尚未校正。完整三个指标区间见 paired_bootstrap.json。']
    (output/'scores.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(f'Scored {n} {split} cases; {len(common)} common across {len(groups)} conditions; {len(failures)} incomplete; {len(comparisons)} paired comparisons')
    return report,comparisons


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=Path('outputs/dev50'))
    p.add_argument('--bootstrap',type=int,default=5000)
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--data',type=Path,help='Relocated data directory; frozen hashes must match')
    args = p.parse_args()
    if args.bootstrap < 100:
        p.error('Use at least 100 bootstrap resamples')
    score(args.output,args.bootstrap,args.seed,data=args.data)
