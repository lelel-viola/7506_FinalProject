"""Frozen four-condition CAIL test plan. Prepare and estimate run offline."""

import argparse
import json
import os
from pathlib import Path

import numpy as np
import sklearn

from dev_experiments import conditions, match_cases
from pilot20 import QWEN_MODEL, SYSTEM, build_request, encoded, execute, file_hash, model_api, read_json, read_rows, save, sha
from prepare_cail import normalized


SCHEMA = 'final-test-v1'
MODEL = 'deepseek-flash'
RETRIEVAL = 'char24'
SEED = 42
K = 1
NEAR_THRESHOLD = 0.90
MIN_SIMILARITY = 0.0
TIMEOUT = 60
RETRIES = 2
GROUPS = conditions(['base'], [RETRIEVAL], [K], False)
SOURCE_FILES = ('test_inputs.jsonl', 'test_labels.jsonl', 'dev_inputs.jsonl',
                'reference_pool.jsonl', 'data_report.json', 'dedup_tfidf.json')
DEFAULT_OUTPUT = Path('outputs/final_test')
PRICING = {
    'checked_on': '2026-11-29',
    'source': 'https://api-docs.deepseek.com/zh-cn/quick_start/pricing/',
    'cny_per_million_tokens': {
        'off_peak': {'cache_hit': 0.02, 'cache_miss': 1.0, 'output': 4.0},
        'peak': {'cache_hit': 0.04, 'cache_miss': 2.0, 'output': 8.0},
    },
}
QWEN_PRICING = {
    'checked_on': '2026-12-02',
    'source': 'https://www.qianwenai.com/models/qwen3.8-flash#pricing',
    'cny_per_million_tokens': {
        'standard': {'cache_hit': 0.1, 'cache_miss': 0.8, 'output': 2.7},
    },
}


def request_template(model=MODEL):
    template = build_request({'case_id':'', 'fact':''}, [], [], 'fact_only', model)['payload']
    return {key:value for key,value in template.items() if key != 'messages'}


def frozen_config(model=MODEL):
    return {
        'endpoint': model_api(model)[0],
        'model': model,
        'published_model_release': 'DeepSeek-V4.1-Flash-1017' if model == MODEL else None,
        'observed_dev_fingerprint': 'bc19ba97cbe016479903222bb1578db6' if model == MODEL else None,
        'prompt': {'version': 'base', 'system': SYSTEM, 'request_template': request_template(model)},
        'groups': GROUPS,
        'retrieval': {'method': RETRIEVAL, 'char_ngrams': [2,4], 'maximum_features': 120000,
                      'top_k': K, 'near_threshold': NEAR_THRESHOLD, 'min_similarity_exclusive': MIN_SIMILARITY,
                      'fit_source': 'reference_pool facts', 'tie_break': 'ascending case_id'},
        'failure_policy': {'timeout_seconds': TIMEOUT, 'transient_http_retry_limit': RETRIES,
                           'transient_http_codes': [429,500,502,503,504], 'stop_on_invalid_response': True,
                           'unknown_outcome': 'manual reconciliation; never automatically resend',
                           'missing_prediction': 'report completion; paired analyses on common valid cases',
                           'missing_reference': 'stop offline preparation; do not substitute a different condition'},
        'bootstrap': {'repeats': 5000, 'seed': SEED, 'confidence': 0.95},
        'no_web_tools': True,
    }


def load_plan(output):
    manifest = read_json(output/'manifest.json')
    model = manifest.get('model')
    if model not in (MODEL, QWEN_MODEL) or manifest.get('schema') != SCHEMA or manifest.get('config') != frozen_config(model):
        raise ValueError('Output does not match the frozen final test configuration')
    requests = read_rows(output/'requests.jsonl')
    if len(requests) != manifest['request_count'] or sha(requests) != manifest['requests_hash']:
        raise ValueError('Prepared requests changed')
    if file_hash(output/'references.jsonl') != manifest['references_sha256']:
        raise ValueError('Prepared references changed')
    return manifest, requests


def check_disjoint(queries, pool, dev):
    collection_ids = [{row['case_id'] for row in rows} for rows in (queries,pool,dev)]
    collection_facts = [{normalized(row['fact']) for row in rows} for rows in (queries,pool,dev)]
    for collection in (collection_ids, collection_facts):
        if any(len(keys) != len(rows) for keys,rows in zip(collection,(queries,pool,dev))):
            raise ValueError('Duplicate ID or normalized fact within a dataset split')
        if any(collection[i] & collection[j] for i,j in ((0,1),(0,2),(1,2))):
            raise ValueError('Dataset splits overlap')


def prepare(data, output, model=MODEL):
    fingerprints = {name:file_hash(data/name) for name in SOURCE_FILES}
    if (output/'manifest.json').exists():
        manifest,_ = load_plan(output)
        if manifest['model'] != model:
            raise ValueError('Use a new output directory to prepare a different model')
        if manifest['source'] != str(data.resolve()) or manifest['source_sha256'] != fingerprints:
            raise ValueError('Dataset changed since the test plan was prepared')
        print(f"Verified {manifest['request_count']} frozen requests. No API calls.")
        return manifest
    if any(path.name != 'runner.lock' for path in output.iterdir()):
        raise ValueError('Use an empty output directory for a new plan')
    queries = sorted(read_rows(data/'test_inputs.jsonl'), key=lambda r:r['case_id'])
    pool = sorted(read_rows(data/'reference_pool.jsonl'), key=lambda r:r['case_id'])
    dev = read_rows(data/'dev_inputs.jsonl')
    report = read_json(data/'data_report.json')
    sizes = report['final_sizes']
    if (len(queries),len(pool),len(dev)) != (sizes['test'],sizes['reference_pool'],sizes['dev']):
        raise ValueError('Dataset counts differ from the preparation report')
    if not queries or any(set(q) != {'case_id','fact'} for q in queries):
        raise ValueError('Expected answer-free test inputs with case_id and fact')
    check_disjoint(queries,pool,dev)
    del dev
    # The article conditions require only this projection of test labels.
    articles = {}
    for row in read_rows(data/'test_labels.jsonl'):
        case_id = row['case_id']
        if case_id in articles or not row['relevant_articles']:
            raise ValueError('Duplicate case ID or missing article list in test labels')
        articles[case_id] = row['relevant_articles']
    ids = [q['case_id'] for q in queries]
    if set(ids) != articles.keys():
        raise ValueError('Test input IDs and article IDs differ')
    selections,diagnostics = match_cases(queries,pool,{},data,[RETRIEVAL],SEED,NEAR_THRESHOLD,
                                        MIN_SIMILARITY,max_references=K,random_control=False)
    missing = [row['case_id'] for row in diagnostics if row['matched'] != K]
    if missing:
        raise ValueError(f'Missing eligible reference for {len(missing)} test cases: {missing[:10]}')
    requests, ref_rows = [], []
    template = request_template(model)
    for query in queries:
        case_id = query['case_id']
        index,similarity = selections[(case_id,RETRIEVAL)][0]
        record = pool[index]
        refs = [{key:record[key] for key in ('case_id','fact','imprisonment')}]
        for experiment,spec in GROUPS.items():
            group = 'fact_law' if spec['law'] else 'fact_only'
            if spec['k']:
                group = 'fact_law_cases' if spec['law'] else 'fact_cases'
            item = build_request(query,articles[case_id],refs,group,model)
            item['experiment'] = experiment
            payload = item['payload']
            body = json.loads(payload['messages'][1]['content'])
            allowed = {'case_id','fact'} | ({'oracle_relevant_articles'} if spec['law'] else set())
            if (set(body['query']) != allowed or body.get('reference_cases',[]) != (refs if spec['k'] else [])
                    or {key:value for key,value in payload.items() if key != 'messages'} != template):
                raise ValueError('Test request violates the frozen input schema')
            requests.append(item)
            if spec['k']:
                ref_rows.append({'case_id':case_id,'experiment':experiment,'requested_k':K,
                                 'references':[{'reference_id':record['case_id'],'similarity':similarity,'rank':1}]})
    if fingerprints != {name:file_hash(data/name) for name in SOURCE_FILES}:
        raise ValueError('Dataset files changed during preparation')
    for filename,rows in (('requests.jsonl', requests),('references.jsonl', ref_rows)):
        with (output/filename).open('w',encoding='utf-8',newline='\n') as stream:
            for item in rows:
                stream.write(encoded(item)+'\n')
    save(output/'case_ids.json',ids)
    dry_run = {'test_cases':len(ids),'reference_pool_size':len(pool),'request_count':len(requests),
               'reference_shortfalls':0,'api_calls':0,'query_sentence_in_input':False}
    save(output/'dry_run_report.json',dry_run)
    manifest = {'schema':SCHEMA, 'config':frozen_config(model), 'model':model, 'groups':GROUPS,
                'case_ids':ids,'sample_size':len(ids),'request_count':len(requests),
                'requests_hash':sha(requests),'references_sha256':file_hash(output/'references.jsonl'),
                'source':str(data.resolve()),'source_sha256':fingerprints,
                'packages':{'numpy':np.__version__,'scikit_learn':sklearn.__version__}}
    save(output/'manifest.json',manifest)
    print(f"Prepared {len(ids)} test cases x {len(GROUPS)} groups = {len(requests)} requests. No API calls.")
    return manifest


def prompt_chars(item):
    return sum(len(message['content']) for message in item['payload']['messages'])


def quote(input_tokens, output_tokens, cache_hits, pricing=PRICING):
    prices = pricing['cny_per_million_tokens']
    return {period:round((cache_hits * rate['cache_hit'] + (input_tokens-cache_hits) * rate['cache_miss']
                          + output_tokens * rate['output'])/1_000_000,4) for period,rate in prices.items()}


def estimate(output, dev_output):
    manifest,requests = load_plan(output)
    model = manifest['model']
    pricing = QWEN_PRICING if model == QWEN_MODEL else PRICING
    dev = read_json(dev_output/'manifest.json')
    dev_requests = read_rows(dev_output/'requests.jsonl')
    if sha(dev_requests) != dev['requests_hash'] or dev['model'] != model:
        raise ValueError('Dev calibration requests or model differ')
    final_chars = {group:0 for group in GROUPS}
    final_counts = {group:0 for group in GROUPS}
    for item in requests:
        group = item['experiment']
        final_chars[group] += prompt_chars(item)
        final_counts[group] += 1
    totals = {group:{'n':0,'chars':0,'input':0,'output':0,'cache_hit':0} for group in GROUPS}
    for item in dev_requests:
        group = item['experiment']
        if group not in GROUPS:
            continue
        identity = sha([item['case_id'],item['model'],group])
        record = read_json(dev_output/'responses'/(identity+'.json'))
        if record['status'] != 'success' or record['request_hash'] != item['request_hash']:
            raise ValueError('Dev calibration requires saved successful predictions')
        usage = record['attempts'][-1]['usage']
        t = totals[group]
        t['n'] += 1
        t['chars'] += prompt_chars(item)
        t['input'] += usage['prompt_tokens']
        t['output'] += usage['completion_tokens']
        t['cache_hit'] += usage.get('prompt_cache_hit_tokens') or (
            usage.get('prompt_tokens_details') or {}).get('cached_tokens') or 0
    by_group = {}
    for group,t in totals.items():
        if t['n'] != dev['sample_size']:
            raise ValueError('Dev calibration has incomplete group coverage')
        projected_input = round(t['input'] * final_chars[group] / t['chars'])
        by_group[group] = {
            'dev_n':t['n'],'dev_mean_input':t['input']/t['n'],'dev_mean_output':t['output']/t['n'],
            'requests':final_counts[group],'input_tokens_estimated':projected_input,
            'output_tokens_estimated':round(t['output'] * final_counts[group] / t['n']),
            'dev_cache_share_scenario_tokens':round(projected_input * t['cache_hit']/t['input']),
        }
    input_tokens = sum(r['input_tokens_estimated'] for r in by_group.values())
    output_tokens = sum(r['output_tokens_estimated'] for r in by_group.values())
    cache_hits = sum(r['dev_cache_share_scenario_tokens'] for r in by_group.values())
    max_output_tokens = len(requests) * request_template(model)['max_tokens']
    report = {'pricing':pricing,'method':'dev measured token-per-character by group, scaled to frozen test prompt lengths',
              'request_count':len(requests),'input_tokens_estimated':input_tokens,
              'output_tokens_estimated':output_tokens,'groups':by_group,
              'cny_with_dev_cache_share':quote(input_tokens,output_tokens,cache_hits,pricing),
              'cny_without_cache':quote(input_tokens,output_tokens,0,pricing),
              'cny_without_cache_and_all_outputs_at_token_limit':quote(input_tokens,max_output_tokens,0,pricing),
              'estimate_notes':'Cache is a scenario only. Actual billing depends on token usage, time and retries.'}
    save(output/'cost_estimate.json',report)
    print(f"Estimated usage: {input_tokens:,} input + {output_tokens:,} output tokens.")
    print('CNY without cache:',report['cny_without_cache'])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=('prepare','estimate','run'))
    parser.add_argument('--data',type=Path,default=Path('outputs/expanded'))
    parser.add_argument('--dev',type=Path,default=Path('outputs/dev50'))
    parser.add_argument('--output',type=Path,default=DEFAULT_OUTPUT)
    parser.add_argument('--model',choices=(MODEL,QWEN_MODEL),help='Model for prepare; run and estimate read the saved plan')
    parser.add_argument('--max-new',type=int,default=1)
    failure_action = parser.add_mutually_exclusive_group()
    failure_action.add_argument('--retry-failed',action='store_true')
    failure_action.add_argument('--skip-invalid-predictions',action='store_true',
                                help='Skip saved predictions with an invalid pred_months value during run')
    args = parser.parse_args()
    if args.model is not None and args.stage != 'prepare':
        parser.error('--model is only used with prepare')
    if args.skip_invalid_predictions and args.stage != 'run':
        parser.error('--skip-invalid-predictions is only used with run')
    if args.max_new < 1:
        parser.error('--max-new must be positive')
    output = args.output
    if args.stage == 'estimate':
        estimate(output,args.dev)
        return
    if args.stage == 'prepare':
        output.mkdir(parents=True,exist_ok=True)
    lock = output/'runner.lock'
    fd = os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    try:
        os.close(fd)
        if args.stage == 'prepare':
            prepare(args.data,output,args.model or MODEL)
        else:
            manifest,_ = load_plan(output)
            execute(output,args.max_new,TIMEOUT,RETRIES,args.retry_failed,expected_requests=manifest['request_count'],
                    expected_model=manifest['model'],stop_on_invalid=True,
                    skip_invalid_predictions=args.skip_invalid_predictions)
    finally:
        lock.unlink()


if __name__ == '__main__':
    main()
