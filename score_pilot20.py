"""Offline scoring. Query imprisonment is read only here, never by the API runner."""
import argparse
from pathlib import Path
import statistics

from pilot20 import GROUPS, file_hash, read_json, read_rows, save, sha


def metrics(predictions, truth, ids):
    errors = [abs(predictions[i]-truth[i]) for i in ids]
    return {'n':len(errors),'mae_months':statistics.mean(errors) if errors else None,
            'within_3':sum(e<=3 for e in errors)/len(errors) if errors else None,
            'within_6':sum(e<=6 for e in errors)/len(errors) if errors else None}


def score(output):
    manifest = read_json(output/'manifest.json')
    data = Path(manifest['source'])
    for name, digest in manifest['source_sha256'].items():
        if file_hash(data/name) != digest:
            raise ValueError('Source changed since dry-run: '+name)
    ids = manifest['case_ids']
    assert len(ids) == len(set(ids)) == 20
    truth = {r['case_id']:r['imprisonment'] for r in read_rows(data/'dev_labels.jsonl')}
    pool = {r['case_id']:r for r in read_rows(data/'reference_pool.jsonl')}
    matches = {r['case_id']:r['references'] for r in read_rows(data/'dev_references.jsonl')}
    median = statistics.median(r['imprisonment'] for r in pool.values())
    baselines = {'reference_pool_median':{i:median for i in ids},
                 'two_references_mean':{i:statistics.mean(pool[m['reference_id']]['imprisonment'] for m in matches[i]) for i in ids}}
    requests = read_rows(output/'requests.jsonl')
    assert sha(requests) == manifest['requests_hash']
    predictions = {g:{} for g in GROUPS}
    failures = []
    for request in requests:
        ident, group = request['case_id'],request['experiment']
        path = output/'responses'/(sha([ident,request['model'],group])+'.json')
        response = read_json(path) if path.exists() else {'status':'not_requested'}
        if path.exists():
            assert response['request_hash'] == request['request_hash']
        value = response.get('pred_months')
        if response['status'] == 'success' and type(value) is int and 1 <= value <= 120:
            predictions[group][ident] = value
        else:
            failures.append({'case_id':ident,'experiment':group,'status':response['status']})
    common = [i for i in ids if all(i in predictions[g] for g in GROUPS)]
    report = {'model':manifest['model'],'expected_per_group':20,'common_valid_n':len(common),
              'common_valid_case_ids':common,'groups':{},'baselines':{},
              'notes':'MAE和命中率分母为有效样本；组间比较只使用四组共同有效案件。未调用API时模型指标为null，不是假造预测。'}
    for group,preds in predictions.items():
        report['groups'][group] = {'completed':len(preds),'completion_rate':len(preds)/20,
                                  'valid_only':metrics(preds,truth,list(preds)),
                                  'common_valid':metrics(preds,truth,common)}
    for name,preds in baselines.items():
        report['baselines'][name] = {'all_20':metrics(preds,truth,ids),
                                    'common_valid':metrics(preds,truth,common)}
    report['baselines']['reference_pool_median']['constant_months'] = median
    report['failures'] = failures
    save(output/'scores.json',report)
    save(output/'failures.json',failures)
    save(output/'baseline_predictions.json',baselines)
    lines = ['# Pilot20 评分结果','',f"模型：{manifest['model']}；四组共同有效案件：{len(common)}/20。",'',
             '| 实验 | 完成数 | 完成率 | 有效样本MAE(月) | ≤3月 | ≤6月 |',
             '| --- | ---: | ---: | ---: | ---: | ---: |']
    def show(value):
        return 'NA' if value is None else f'{value:.4f}'
    for group,entry in report['groups'].items():
        m = entry['valid_only']
        lines.append(f"| {group} | {entry['completed']}/20 | {entry['completion_rate']:.0%} | {show(m['mae_months'])} | {show(m['within_3'])} | {show(m['within_6'])} |")
    lines.extend(['','组间比较使用 scores.json 中 common_valid 指标；没有共同有效案件时不作效果比较。','',
                  '| 简单基线（全部20条） | MAE(月) | ≤3月 | ≤6月 |','| --- | ---: | ---: | ---: |'])
    for name,entry in report['baselines'].items():
        m = entry['all_20']
        lines.append(f"| {name} | {show(m['mae_months'])} | {show(m['within_3'])} | {show(m['within_6'])} |")
    (output/'scores.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print('\n'.join(lines))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=Path('outputs/pilot20'))
    score(p.parse_args().output)
