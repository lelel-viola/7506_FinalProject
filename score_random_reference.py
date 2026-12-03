"""Compare matched conditions using offline test labels."""

import argparse
from collections import Counter
import json
from pathlib import Path

from pilot20 import file_hash, parse_prediction, read_json, read_rows, save, sha
from random_reference_test import DEFAULT_OUTPUT, FACT, RANDOM, SIMILAR, load_plan, response_file
from score_dev_experiments import paired_bootstrap
from score_pilot20 import metrics


LABELS = {FACT:'仅事实', RANDOM:'事实＋1 条随机案例', SIMILAR:'事实＋1 条相似案例'}
COMPARISONS = (
    ('similar_vs_random',RANDOM,SIMILAR),
    ('random_vs_fact',FACT,RANDOM),
    ('similar_vs_fact',FACT,SIMILAR),
)


def read_response(output, item):
    path = response_file(output,item)
    if not path.exists():
        return {'status':'not_requested'}
    record = read_json(path)
    if any(record[key] != item[key] for key in ('case_id','model','experiment','request_hash')):
        raise ValueError(f'Response identity differs from its request: {path}')
    return record


def verified_prediction(record, manifest):
    raw = json.loads(record['attempts'][-1]['raw_response'])
    if raw.get('model') != manifest['model'] or raw.get('system_fingerprint') != manifest['backend_fingerprint']:
        raise ValueError('Response differs from the verified original backend')
    prediction = parse_prediction(raw)
    if prediction != record['pred_months']:
        raise ValueError('Raw response and saved prediction differ')
    return prediction


def score_matched(output, data, manifest, requests, labels, comparison_defs, *,
                  title, primary_note, usage_key, preparation_key):
    ids = manifest['case_ids']
    truth_path = data/'test_labels.jsonl'
    if file_hash(truth_path) != manifest['test_labels_sha256']:
        raise ValueError('Test labels differ from the original evaluation')
    label_rows = read_rows(truth_path)
    truth = {row['case_id']:row['imprisonment'] for row in label_rows}
    if len(truth) != len(label_rows) or set(truth) != set(ids):
        raise ValueError('Unexpected test label IDs')
    controls = read_rows(output/'control_predictions.jsonl')
    if len(set(ids)) != len(ids) or [row['case_id'] for row in controls] != ids or [item['case_id'] for item in requests] != ids:
        raise ValueError('Comparison conditions must cover the same cases')
    new_group, = {item['experiment'] for item in requests}
    if new_group not in labels:
        raise ValueError('Unexpected new condition')
    predictions = {group:{row['case_id']:row[group] for row in controls} for group in labels if group != new_group}
    predictions[new_group] = {}
    failures = []
    usage = Counter()
    for item in requests:
        rec = read_response(output,item)
        for attempt in rec.get('attempts',[]):
            for field,value in (attempt.get('usage') or {}).items():
                if type(value) is int:
                    usage[field] += value
        if rec['status'] != 'success':
            failures.append({'case_id':item['case_id'],'status':rec['status']})
            continue
        predictions[new_group][item['case_id']] = verified_prediction(rec,manifest)

    common = [case_id for case_id in ids if all(case_id in p for p in predictions.values())]
    results = {}
    for group in labels:
        preds = predictions[group]
        results[group] = {'completion_rate':len(preds)/len(ids),
                          'valid_only':metrics(preds,truth,list(preds)),
                          'on_common_cases':metrics(preds,truth,common)}
    comparisons = []
    config = manifest['bootstrap']
    for kind,a,b in comparison_defs:
        seed = int(sha([config['seed'],a,b])[:8],16)
        pair = paired_bootstrap(predictions[a],predictions[b],truth,common,config['repeats'],seed)
        comparisons.append({'kind':kind,'a':a,'b':b,**pair})
    report = {'model':manifest['model'],'backend_fingerprint':manifest['backend_fingerprint'],
              'test_cases':len(ids),'all_conditions_common_n':len(common),'all_conditions_common_ids':common,
              'groups':results,usage_key:dict(usage),
              'failure_count':len(failures),'primary_comparison':comparison_defs[0][0],
              'primary_metric':'mae_months',preparation_key:read_json(output/'dry_run_report.json')}
    save(output/'scores.json',report)
    save(output/'failures.json',failures)
    save(output/'paired_bootstrap.json',{'delta':'B minus A','common_case_ids':common,
         'confidence':config['confidence'],'bootstrap_repeats':config['repeats'],'comparisons':comparisons})

    def show(value, pattern='.4f'):
        return 'NA' if value is None else format(value,pattern)

    lines = [f'# {title}','',f'{len(labels)} 组共同有效案件为 **{len(common)}/{len(ids)}**。','',
             '| 条件 | 有效数 | 完成率 | 共同样本 MAE（月） | 误差 ≤3 月 | 误差 ≤6 月 |',
             '| --- | ---: | ---: | ---: | ---: | ---: |']
    for group,label in labels.items():
        row = results[group]
        m = row['on_common_cases']
        lines.append(f"| {label} | {row['valid_only']['n']} | {row['completion_rate']:.2%} | "
                     f"{show(m['mae_months'])} | {show(m['within_3'],'.2%')} | {show(m['within_6'],'.2%')} |")
    lines.extend(['',f'{primary_note} 以下差值为 B − A，负的 MAE 差值表示 B 误差更低。','',
                  '| 比较（A → B） | n | MAE 差值（月） | 配对 95% 置信区间（月） |',
                  '| --- | ---: | ---: | --- |'])
    for row in comparisons:
        m = row['metrics']['mae_months'] if row['metrics'] else {}
        ci = m.get('ci95')
        interval = f'[{ci[0]:+.4f}, {ci[1]:+.4f}]' if ci is not None else 'NA'
        lines.append(f"| {labels[row['a']]} → {labels[row['b']]} | {row['n']} | "
                     f"{show(m.get('delta_b_minus_a'),'+.4f')} | {interval} |")
    lines.extend(['','置信区间在各组共同有效案件上逐案配对重采样。随机案例使用一个固定种子，'
                  '区间反映案件抽样变异。完整的命中率差值及区间见 `paired_bootstrap.json`。'])
    (output/'scores.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return report,comparisons


def score(output, data):
    manifest, requests = load_plan(output)
    report, comparisons = score_matched(
        output, data, manifest, requests, LABELS, COMPARISONS,
        title='随机参考对照评分', primary_note='主要对比为相似案例组与随机案例组。',
        usage_key='recorded_random_group_token_usage', preparation_key='random_reference_matching',
    )
    print(f"{report['all_conditions_common_n']} common across 3 conditions; {report['failure_count']} random requests incomplete.")
    return report, comparisons


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=DEFAULT_OUTPUT)
    parser.add_argument('--data',type=Path,default=Path('outputs/expanded'))
    args = parser.parse_args()
    score(args.output,args.data)
