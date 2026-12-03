"""Add a length-matched random-reference condition to the completed theft test."""

import argparse
import copy
import json
import os
from pathlib import Path
import random
import statistics

from dev_experiments import load_dedup, vec_for
from final_test import load_plan as load_original_plan
from pilot20 import encoded, execute, file_hash, parse_prediction, read_json, read_rows, save, sha
from prepare_cail import normalized


DEFAULT_OUTPUT = Path('outputs/random_reference_test')
SCHEMA = 'random-reference-test-v1'
FACT = 'base__fact_only'
SIMILAR = 'base__char24__k1__fact_cases'
RANDOM = 'base__random__k1__fact_cases'
SEED = 42
LENGTH_TOLERANCE = 0.10


def response_file(output, item):
    identity = [item[field] for field in ('case_id','model','experiment')]
    return output/'responses'/(sha(identity)+'.json')


def write_rows(path, rows):
    with path.open('w',encoding='utf-8',newline='\n') as stream:
        for row in rows:
            stream.write(encoded(row)+'\n')


def cosine(left, right):
    return float(left.multiply(right).sum())


def choose_candidate(case_id, length, lengths, eligible):
    rng = random.Random(int(sha([SEED,case_id,RANDOM])[:16],16))
    target = length * LENGTH_TOLERANCE
    indices = range(len(lengths))
    band = [i for i in indices if abs(lengths[i]-length) <= target]
    rng.shuffle(band)
    for index in band:
        if eligible(index):
            return index,'within_10_percent'
    outside = [i for i in indices if abs(lengths[i]-length) > target]
    rng.shuffle(outside)
    outside.sort(key=lambda i:abs(lengths[i]-length))
    for index in outside:
        if eligible(index):
            return index,'nearest_available'
    raise ValueError(f'No eligible random reference for {case_id}')


def completed_controls(original, manifest, requests):
    controls = {}
    fingerprints = set()
    model = manifest['model']
    for item in requests:
        group = item['experiment']
        if group not in (FACT,SIMILAR):
            continue
        record = read_json(response_file(original,item))
        if record['status'] != 'success' or any(record[field] != item[field] for field in (
                'case_id','model','experiment','request_hash')):
            raise ValueError('Original comparison requires matching saved success records')
        raw = json.loads(record['attempts'][-1]['raw_response'])
        fingerprint = raw.get('system_fingerprint')
        if raw.get('model') != model or not fingerprint or parse_prediction(raw) != record['pred_months']:
            raise ValueError('Original raw response does not match the expected model or prediction')
        fingerprints.add(fingerprint)
        key = item['case_id'],group
        if key in controls:
            raise ValueError('Duplicate original prediction')
        controls[key] = {'request':item, 'pred_months':record['pred_months']}
    if len(controls) != 2 * len(manifest['case_ids']) or len(fingerprints) != 1:
        raise ValueError('Original groups must cover all cases with one backend fingerprint')
    return controls,fingerprints.pop()


def setup_pairs(ids, controls, pool):
    """Check both original conditions and extract their shared query and retrieved reference."""
    pairs = []
    for case_id in ids:
        base = controls[(case_id,FACT)]['request']['payload']
        similar = controls[(case_id,SIMILAR)]['request']['payload']
        base_body = json.loads(base['messages'][1]['content'])
        body = json.loads(similar['messages'][1]['content'])
        without_reference = copy.deepcopy(similar)
        without_reference['messages'][1]['content'] = base['messages'][1]['content']
        if (set(base_body) != {'query'} or set(body) != {'query','reference_cases'}
                or body['query'] != base_body['query'] or set(body['query']) != {'case_id','fact'}
                or body['query']['case_id'] != case_id or without_reference != base
                or len(body['reference_cases']) != 1):
            raise ValueError('Original conditions are not the expected matched comparisons')
        retrieved = body['reference_cases'][0]
        index = pool[retrieved['case_id']]
        pairs.append((body['query']['fact'],index,retrieved))
    return pairs


def prepare(original, data, output):
    if output.resolve() in (original.resolve(),data.resolve()):
        raise ValueError('Use a separate directory for the add-on experiment')
    manifest,original_requests = load_original_plan(original)
    base_hash = file_hash(original/'manifest.json')
    source_hashes = manifest['source_sha256']
    for name in ('reference_pool.jsonl','data_report.json','dedup_tfidf.json','test_inputs.jsonl'):
        if file_hash(data/name) != source_hashes[name]:
            raise ValueError(f'Inputs differ from original test: {name}')
    if (output/'manifest.json').exists():
        saved,_ = load_plan(output)
        if saved['original_manifest_sha256'] != base_hash or saved['test_labels_sha256'] != source_hashes['test_labels.jsonl']:
            raise ValueError('Original test plan changed; use a new output directory')
        print(f"Verified {saved['request_count']} prepared random-reference requests. No API calls.")
        return
    if any(p.name != 'runner.lock' for p in output.iterdir()):
        raise ValueError('Prepare requires a new output directory')

    ids = manifest['case_ids']
    controls,fingerprint = completed_controls(original,manifest,original_requests)
    pool = sorted(read_rows(data/'reference_pool.jsonl'),key=lambda r:r['case_id'])
    pool_index = {row['case_id']:i for i,row in enumerate(pool)}
    if len(pool_index) != len(pool) or set(ids) & pool_index.keys():
        raise ValueError('Reference pool must have distinct IDs disjoint from test cases')
    pairs = setup_pairs(ids,controls,pool_index)
    pool_facts = [row['fact'] for row in pool]
    query_facts = [fact for fact,_,_ in pairs]
    normalized_pool = [normalized(fact) for fact in pool_facts]
    lengths = list(map(len,pool_facts))
    dedup,original_threshold = load_dedup(data)
    retrieval = manifest['config']['retrieval']
    threshold = retrieval['near_threshold']
    if original_threshold != threshold:
        raise ValueError('Expected the original near-duplicate threshold')
    vec = vec_for(tuple(retrieval['char_ngrams']),retrieval['maximum_features'])
    print(f'Indexing {len(pool)} training references for duplicate checks',flush=True)
    spaces = ((dedup.transform(query_facts),dedup.transform(pool_facts)),)
    retrieval_pool = vec.fit_transform(pool_facts)
    spaces += ((vec.transform(query_facts),retrieval_pool),)

    requests, matches, control_rows = [], [], []
    for qi,(case_id,(fact,retrieved_index,retrieved)) in enumerate(zip(ids,pairs)):
        expected_reference = {k:pool[retrieved_index][k] for k in ('case_id','fact','imprisonment')}
        if retrieved != expected_reference:
            raise ValueError('Original reference does not match the training pool')
        excluded_text = {normalized(fact),normalized_pool[retrieved_index]}
        query_rows = [queries[qi] for queries,_ in spaces]
        retrieved_rows = [matrix[retrieved_index] for _,matrix in spaces]

        def eligible(index):
            if normalized_pool[index] in excluded_text:
                return False
            for query_row,retrieved_row,(_,matrix) in zip(query_rows,retrieved_rows,spaces):
                candidate = matrix[index]
                if cosine(query_row,candidate) >= threshold or cosine(retrieved_row,candidate) >= threshold:
                    return False
            return True

        target_length = lengths[retrieved_index]
        index,selection = choose_candidate(case_id,target_length,lengths,eligible)
        reference = {key:pool[index][key] for key in ('case_id','fact','imprisonment')}
        request = copy.deepcopy(controls[(case_id,SIMILAR)]['request'])
        body = json.loads(request['payload']['messages'][1]['content'])
        body['reference_cases'] = [reference]
        request['payload']['messages'][1]['content'] = encoded(body)
        request['experiment'] = RANDOM
        request['request_hash'] = sha(request['payload'])
        requests.append(request)
        control_rows.append({'case_id':case_id, **{group:controls[(case_id,group)]['pred_months'] for group in (FACT,SIMILAR)}})
        matches.append({'case_id':case_id,'similar_reference_id':retrieved['case_id'],
                        'random_reference_id':reference['case_id'], 'similar_fact_chars':target_length,
                        'random_fact_chars':lengths[index], 'length_selection':selection,
                        'relative_length_gap':abs(lengths[index]-target_length)/target_length,
                        'similar_query_cosine':cosine(query_rows[-1],retrieved_rows[-1]),
                        'random_query_cosine':cosine(query_rows[-1],retrieval_pool[index])})
        if (qi+1)%250 == 0:
            print(f'Matched reference lengths for {qi+1}/{len(ids)} cases',flush=True)

    for filename, rows in (('requests.jsonl',requests),('references.jsonl',matches),('control_predictions.jsonl',control_rows)):
        write_rows(output/filename,rows)
    summary = {'test_cases':len(ids),'original_predictions_reused':len(control_rows)*2,
               'random_requests':len(requests),'random_seed':SEED,'length_tolerance':LENGTH_TOLERANCE,
               'matched_within_tolerance':sum(m['length_selection']=='within_10_percent' for m in matches),
               'median_absolute_relative_length_gap':statistics.median(m['relative_length_gap'] for m in matches),
               'max_absolute_relative_length_gap':max(m['relative_length_gap'] for m in matches),
               'mean_similar_query_cosine':statistics.mean(m['similar_query_cosine'] for m in matches),
               'mean_random_query_cosine':statistics.mean(m['random_query_cosine'] for m in matches),
               'api_calls':0}
    save(output/'dry_run_report.json',summary)
    save(output/'manifest.json',{
        'schema':SCHEMA,'model':manifest['model'],'backend_fingerprint':fingerprint,'case_ids':ids,
        'request_count':len(requests),'requests_hash':sha(requests),'bootstrap':manifest['config']['bootstrap'],
        'original_manifest_sha256':base_hash,'original_requests_hash':manifest['requests_hash'],
        'reference_pool_sha256':source_hashes['reference_pool.jsonl'],'test_labels_sha256':source_hashes['test_labels.jsonl'],
        'control_predictions_sha256':file_hash(output/'control_predictions.jsonl'),
        'references_sha256':file_hash(output/'references.jsonl'),
        'selection':{'seed':SEED,'length_tolerance':LENGTH_TOLERANCE,'length_unit':'characters',
                     'fallback':'nearest eligible length','near_duplicate_threshold':threshold},
        'failure_policy':manifest['config']['failure_policy'],
    })
    print(f'Prepared {len(requests)} new requests and reused {len(control_rows)*2} original predictions. No API calls.')


def load_plan(output):
    manifest = read_json(output/'manifest.json')
    if manifest.get('schema') != SCHEMA:
        raise ValueError('Not a random-reference experiment plan')
    requests = read_rows(output/'requests.jsonl')
    if sha(requests) != manifest['requests_hash'] or len(requests) != manifest['request_count']:
        raise ValueError('Prepared random requests changed')
    for name,key in (('control_predictions.jsonl','control_predictions_sha256'),('references.jsonl','references_sha256')):
        if file_hash(output/name) != manifest[key]:
            raise ValueError(f'Prepared file changed: {name}')
    return manifest, requests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=('prepare','run'))
    parser.add_argument('--data',type=Path,default=Path('outputs/expanded'))
    parser.add_argument('--original',type=Path,default=Path('outputs/final_test'))
    parser.add_argument('--output',type=Path,default=DEFAULT_OUTPUT)
    parser.add_argument('--max-new',type=int,default=1)
    parser.add_argument('--retry-failed',action='store_true')
    args = parser.parse_args()
    if args.max_new < 1:
        parser.error('--max-new must be positive')
    output = args.output
    if args.stage == 'prepare':
        output.mkdir(parents=True,exist_ok=True)
    lock = output/'runner.lock'
    fd = os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    try:
        os.close(fd)
        if args.stage == 'prepare':
            prepare(args.original,args.data,output)
        else:
            manifest,_ = load_plan(output)
            policy = manifest['failure_policy']
            execute(output,args.max_new,policy['timeout_seconds'],policy['transient_http_retry_limit'],args.retry_failed,
                    expected_requests=manifest['request_count'],expected_model=manifest['model'],stop_on_invalid=True,
                    expected_fingerprint=manifest['backend_fingerprint'])
    finally:
        lock.unlink()


if __name__ == '__main__':
    main()
