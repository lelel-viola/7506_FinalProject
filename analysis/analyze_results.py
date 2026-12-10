"""Offline analysis of saved CAIL predictions; no model or API calls."""
import argparse
import csv
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('repository', type=Path)
    parser.add_argument('--output', type=Path, default=Path('.'))
    args = parser.parse_args()
    root, out = args.repository, args.output
    out.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(line) for line in (root/'outputs/final_test/case_errors.jsonl').read_text().splitlines()]
    groups = {'fact_only':'base__fact_only', 'fact_law':'base__fact_law',
              'fact_cases':'base__char24__k1__fact_cases',
              'fact_law_cases':'base__char24__k1__fact_law_cases'}
    baseline, cases = groups['fact_only'], groups['fact_cases']
    summary = []
    for lo, hi in [(1,6),(7,12),(13,36),(37,60),(61,120)]:
        subset = [r for r in rows if lo <= r['true_months'] <= hi]
        item = {'term_months':f'{lo}-{hi}', 'n':len(subset)}
        for label, group in groups.items():
            errors = [r['absolute_errors'][group] for r in subset]
            item[label+'_mae'] = sum(errors)/len(errors)
            item[label+'_over6_rate'] = sum(e>6 for e in errors)/len(errors)
        item['case_minus_fact_mae'] = item['fact_cases_mae']-item['fact_only_mae']
        summary.append(item)
    with (out/'term_group_analysis.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[0]))
        writer.writeheader(); writer.writerows(summary)
    changes = []
    for r in rows:
        changes.append({'case_id':r['case_id'], 'true_months':r['true_months'],
            'fact_prediction':r['predictions'][baseline], 'case_prediction':r['predictions'][cases],
            'fact_error':r['absolute_errors'][baseline], 'case_error':r['absolute_errors'][cases],
            'error_change':r['absolute_errors'][cases]-r['absolute_errors'][baseline]})
    with (out/'per_case_changes.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f, fieldnames=list(changes[0]))
        writer.writeheader(); writer.writerows(changes)
    ordered=sorted(changes,key=lambda r:(r['error_change'],r['case_id']))
    (out/'case_review_candidates.json').write_text(json.dumps({
        'note':'Post-hoc extreme-case selection for inspection, not a representative sample or causal explanation.',
        'most_improved':ordered[:10], 'most_worsened':ordered[-10:][::-1]
    },ensure_ascii=False,indent=2))
    counts={name:sum(check(r['error_change']) for r in changes) for name,check in
            [('improved',lambda d:d<0),('worsened',lambda d:d>0),('unchanged',lambda d:d==0)]}
    (out/'analysis_summary.json').write_text(json.dumps({'counts':counts,'term_groups':summary},indent=2))
    print(json.dumps(counts))


if __name__=='__main__':
    main()
