"""Prepare, run, and score comparisons that omit the reference term."""

import argparse
import copy
import json
import os
from pathlib import Path

from final_test import DEFAULT_OUTPUT as ORIGINAL_OUTPUT, load_plan as load_original_plan
from pilot20 import encoded, execute, file_hash, read_json, read_rows, save, sha
from random_reference_test import DEFAULT_OUTPUT as RANDOM_OUTPUT, FACT, RANDOM, SIMILAR, load_plan as load_random_plan, write_rows
from score_random_reference import read_response, score_matched, verified_prediction


DEFAULT_OUTPUT = Path('outputs/reference_term_ablation')
SIMILAR_OUTPUT = Path('outputs/similar_reference_ablation')
SCHEMA = 'reference-term-ablation-v1'
SIMILAR_SCHEMA = 'similar-reference-ablation-v1'
NO_TERM = 'base__random__k1__fact_cases_no_term'
SIMILAR_NO_TERM = 'base__char24__k1__fact_cases_no_term'
NO_TERM_GROUPS = {RANDOM: NO_TERM, SIMILAR: SIMILAR_NO_TERM}
LABELS = {FACT: '仅事实', NO_TERM: '事实＋随机案例事实', RANDOM: '事实＋同一随机案例事实和刑期'}
COMPARISONS = (
    ('with_term_vs_without_term', NO_TERM, RANDOM),
    ('without_term_vs_fact', FACT, NO_TERM),
    ('with_term_vs_fact', FACT, RANDOM),
)
SIMILAR_LABELS = {
    NO_TERM: '事实＋随机案例事实', SIMILAR_NO_TERM: '事实＋相似案例事实',
    RANDOM: '事实＋随机案例事实和刑期', SIMILAR: '事实＋相似案例事实和刑期',
}
SIMILAR_COMPARISONS = (
    ('similar_vs_random_without_term', NO_TERM, SIMILAR_NO_TERM),
    ('similar_vs_random_with_term', RANDOM, SIMILAR),
    ('similar_with_term_vs_without_term', SIMILAR_NO_TERM, SIMILAR),
    ('random_with_term_vs_without_term', NO_TERM, RANDOM),
)


def request_without_term(item):
    if item['experiment'] not in NO_TERM_GROUPS or item['uses_true_query_articles'] or sha(item['payload']) != item['request_hash']:
        raise ValueError('Expected an unchanged reference request without query law labels')
    request = copy.deepcopy(item)
    message = request['payload']['messages'][1]
    body = json.loads(message['content'])
    if set(body) != {'query', 'reference_cases'} or set(body['query']) != {'case_id', 'fact'}:
        raise ValueError('Unexpected query fields')
    if body['query']['case_id'] != item['case_id'] or len(body['reference_cases']) != 1:
        raise ValueError('Expected the original query and exactly one reference')
    reference, = body['reference_cases']
    if set(reference) != {'case_id', 'fact', 'imprisonment'} or reference['case_id'] == item['case_id']:
        raise ValueError('Unexpected fields or ID in the reference')
    del reference['imprisonment']
    message['content'] = encoded(body)
    request['experiment'] = NO_TERM_GROUPS[item['experiment']]
    request['request_hash'] = sha(request['payload'])
    return request


def load_plan(output, schema=SCHEMA):
    manifest = read_json(output/'manifest.json')
    requests = read_rows(output/'requests.jsonl')
    if manifest.get('schema') != schema or manifest['requests_hash'] != sha(requests):
        raise ValueError('Ablation request plan changed')
    if len(requests) != manifest['request_count'] or [item['case_id'] for item in requests] != manifest['case_ids']:
        raise ValueError('Ablation plan cases changed')
    if file_hash(output/'control_predictions.jsonl') != manifest['control_predictions_sha256']:
        raise ValueError('Ablation control predictions changed')
    return manifest, requests


def prepare(source, output):
    if source.resolve() == output.resolve():
        raise ValueError('Use a separate output directory for the ablation')
    source_hash = file_hash(source/'manifest.json')
    if (output/'manifest.json').exists():
        manifest, requests = load_plan(output)
        if source_hash != manifest['source_manifest_sha256']:
            raise ValueError('Source random-reference plan differs from the prepared ablation')
        print(f'Verified existing ablation plan for {len(requests)} cases. No API calls.')
        return

    source_plan, original_requests = load_random_plan(source)
    fact_controls = read_rows(source/'control_predictions.jsonl')
    ids = source_plan['case_ids']
    if (not ids or len(set(ids)) != len(ids) or [item['case_id'] for item in original_requests] != ids
            or [row['case_id'] for row in fact_controls] != ids):
        raise ValueError('Original conditions must cover the same unique test cases')
    requests = []
    controls = []
    for item, row in zip(original_requests, fact_controls):
        record = read_response(source, item)
        if record['status'] != 'success':
            raise ValueError(f"Complete the original random condition first: {item['case_id']}")
        controls.append({'case_id': item['case_id'], FACT: row[FACT], RANDOM: verified_prediction(record, source_plan)})
        requests.append(request_without_term(item))

    save_plan(output, SCHEMA, source_plan, {'source_manifest_sha256': source_hash}, requests, controls)


def prepare_similar(original, source, random_ablation, output):
    if output.resolve() in {path.resolve() for path in (original, source, random_ablation)}:
        raise ValueError('Use a separate output directory for the new comparison')
    source_hashes = {
        'original_manifest_sha256': file_hash(original/'manifest.json'),
        'source_manifest_sha256': file_hash(source/'manifest.json'),
        'random_ablation_manifest_sha256': file_hash(random_ablation/'manifest.json'),
    }
    if (output/'manifest.json').exists():
        manifest, requests = load_plan(output, SIMILAR_SCHEMA)
        if any(manifest[key] != value for key, value in source_hashes.items()):
            raise ValueError('Source plans differ from the prepared comparison')
        print(f'Verified existing similar-reference ablation plan for {len(requests)} cases. No API calls.')
        return

    original_plan, all_original_requests = load_original_plan(original)
    source_plan, random_requests = load_random_plan(source)
    ablation_plan, random_no_term = load_plan(random_ablation)
    ids = source_plan['case_ids']
    if (source_plan['original_manifest_sha256'] != source_hashes['original_manifest_sha256']
            or source_plan['original_requests_hash'] != original_plan['requests_hash']
            or ablation_plan['source_manifest_sha256'] != source_hashes['source_manifest_sha256']
            or original_plan['case_ids'] != ids or ablation_plan['case_ids'] != ids
            or any(ablation_plan[key] != source_plan[key] for key in ('model', 'backend_fingerprint', 'test_labels_sha256'))):
        raise ValueError('Expected the original test, matched random, and random ablation plans for the same run')

    similar_requests = [item for item in all_original_requests if item['experiment'] == SIMILAR]
    similar_controls = read_rows(source/'control_predictions.jsonl')
    random_controls = read_rows(random_ablation/'control_predictions.jsonl')
    if (not ids or len(set(ids)) != len(ids) or any([row['case_id'] for row in rows] != ids for rows in (
            similar_requests, random_requests, random_no_term, similar_controls, random_controls))):
        raise ValueError('All conditions must cover the same ordered unique test cases')

    requests = []
    controls = []
    for similar, random, ablated, similar_control, random_control in zip(
            similar_requests, random_requests, random_no_term, similar_controls, random_controls):
        if request_without_term(random) != ablated:
            raise ValueError('Previous random ablation differs beyond removal of the reference term')
        request = request_without_term(similar)
        comparison_payload = copy.deepcopy(request['payload'])
        similar_message = comparison_payload['messages'][1]
        similar_body = json.loads(similar_message['content'])
        random_body = json.loads(ablated['payload']['messages'][1]['content'])
        if similar_body['reference_cases'][0]['case_id'] == random_body['reference_cases'][0]['case_id']:
            raise ValueError('Similar and random conditions must use distinct reference cases')
        similar_body['reference_cases'] = random_body['reference_cases']
        similar_message['content'] = encoded(similar_body)
        if comparison_payload != ablated['payload']:
            raise ValueError('Compared prompts differ beyond the reference case')

        record = read_response(random_ablation, ablated)
        if record['status'] != 'success':
            raise ValueError(f"Complete the random-reference ablation first: {ablated['case_id']}")
        controls.append({'case_id': similar['case_id'], SIMILAR: similar_control[SIMILAR],
                         RANDOM: random_control[RANDOM], NO_TERM: verified_prediction(record, ablation_plan)})
        requests.append(request)

    save_plan(output, SIMILAR_SCHEMA, source_plan, source_hashes, requests, controls)


def save_plan(output, schema, source_plan, source_hashes, requests, controls):
    ids = source_plan['case_ids']
    reused = len(controls) * (len(controls[0]) - 1)
    control_path = output/'control_predictions.jsonl'
    write_rows(output/'requests.jsonl', requests)
    write_rows(control_path, controls)
    save(output/'dry_run_report.json', {
        'test_cases': len(ids), 'new_requests': len(requests), 'original_predictions_reused': reused,
        'deleted_field': 'reference_cases[0].imprisonment', 'api_calls': 0,
    })
    save(output/'manifest.json', {
        'schema': schema, 'case_ids': ids, 'request_count': len(requests), 'requests_hash': sha(requests),
        'control_predictions_sha256': file_hash(control_path), **source_hashes,
        **{key: source_plan[key] for key in (
            'model', 'backend_fingerprint', 'bootstrap', 'test_labels_sha256', 'failure_policy',
        )},
    })
    print(f'Prepared {len(requests)} new requests and reused {reused} original predictions. No API calls.')


def score(output, data, schema=SCHEMA):
    manifest, requests = load_plan(output, schema)
    if schema == SIMILAR_SCHEMA:
        labels, comparisons = SIMILAR_LABELS, SIMILAR_COMPARISONS
        title = '参考案例来源与刑期字段的四组评分'
        primary_note = '主要对比为省略参考刑期时，相似案例组与随机案例组的配对差值。'
    else:
        labels, comparisons = LABELS, COMPARISONS
        title = '参考刑期消融实验评分'
        primary_note = '主要对比为同一随机案例提供刑期与省略刑期。'
    report, comparisons = score_matched(
        output, data, manifest, requests, labels, comparisons,
        title=title, primary_note=primary_note,
        usage_key='recorded_ablation_token_usage', preparation_key='ablation_preparation',
    )
    print(f"{report['all_conditions_common_n']} common across {len(labels)} conditions; {report['failure_count']} ablation requests incomplete.")
    return report, comparisons


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('prepare', 'run', 'score'))
    parser.add_argument('--reference', choices=('random', 'similar'), default='random')
    parser.add_argument('--source', type=Path, default=RANDOM_OUTPUT)
    parser.add_argument('--original', type=Path, default=ORIGINAL_OUTPUT)
    parser.add_argument('--random-ablation', type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--data', type=Path, default=Path('outputs/expanded'))
    parser.add_argument('--max-new', type=int, default=1)
    parser.add_argument('--retry-failed', action='store_true')
    parser.add_argument('--skip-uncertain-case', action='append', default=[], metavar='CASE_ID',
                        help='Leave an existing uncertain response in place and continue with other cases')
    args = parser.parse_args()
    if args.max_new < 1:
        parser.error('--max-new must be positive')
    if args.skip_uncertain_case and args.stage != 'run':
        parser.error('--skip-uncertain-case is only available during run')
    similar = args.reference == 'similar'
    schema = SIMILAR_SCHEMA if similar else SCHEMA
    output = args.output or (SIMILAR_OUTPUT if similar else DEFAULT_OUTPUT)
    if args.stage == 'prepare':
        output.mkdir(parents=True, exist_ok=True)
    elif not (output/'manifest.json').is_file():
        parser.error('Run prepare first')

    lock = output/'runner.lock'
    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    try:
        os.close(fd)
        if args.stage == 'prepare':
            if similar:
                prepare_similar(args.original, args.source, args.random_ablation, output)
            else:
                prepare(args.source, output)
        elif args.stage == 'score':
            score(output, args.data, schema)
        else:
            manifest, _ = load_plan(output, schema)
            skip_cases = set(args.skip_uncertain_case)
            if skip_cases.difference(manifest['case_ids']):
                parser.error('--skip-uncertain-case must name a case in this plan')
            policy = manifest['failure_policy']
            execute(
                output, args.max_new, policy['timeout_seconds'], policy['transient_http_retry_limit'],
                args.retry_failed, expected_requests=manifest['request_count'], expected_model=manifest['model'],
                stop_on_invalid=True, expected_fingerprint=manifest['backend_fingerprint'], skip_uncertain_cases=skip_cases,
            )
    finally:
        lock.unlink()


if __name__ == '__main__':
    main()
