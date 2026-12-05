"""Configurable dev-only experiment planning and resumable prediction. Prepare never calls APIs."""
import argparse
import copy
import json
import os
from pathlib import Path
import random

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from pilot20 import QWEN_MODEL, build_request, encoded, execute, file_hash, model_api, parse_prediction, read_json, read_rows, save, sha
from prepare_cail import normalized

PROMPTS = {
    'base': '',
    'guided': ('请在内部综合涉案金额、行为次数、既遂或未遂、退赔、谅解、自首和前科等已有事实。'
               '资料未说明的情节不要假设。参考案件的行为、金额和量刑情节可能不同，不要直接照抄刑期。'
               '不要输出分析过程，仍只输出指定JSON。'),
}


def vec_for(ngrams, features):
    return TfidfVectorizer(analyzer='char',ngram_range=ngrams,max_features=features,
        preprocessor=normalized,lowercase=False,sublinear_tf=True,dtype=np.float32,norm='l2')


def load_dedup(data):
    report = read_json(data/'data_report.json')
    cfg = report['parameters']
    saved = read_json(data/'dedup_tfidf.json')
    vec = vec_for((cfg['ngram_min'],cfg['ngram_max']),cfg['max_features'])
    vec.set_params(vocabulary=saved['vocabulary'])
    vec.fit(['初始化固定空间'])
    vec.idf_ = np.asarray(saved['idf'],dtype=np.float32)
    return vec, cfg['near_threshold']


def match_cases(queries,pool,stored,data,configs,seed,threshold,min_similarity,*,
                max_references=2,random_control=True):
    """Only query fact enters retrieval; labels and sentence months are never arguments."""
    facts = [r['fact'] for r in pool]
    exact = {}
    for index,fact in enumerate(facts):
        exact.setdefault(normalized(fact),set()).add(index)
    dedup, source_threshold = load_dedup(data)
    if threshold > source_threshold:
        raise ValueError('near-threshold may not exceed original data preparation threshold')
    ref_matrix = dedup.transform(facts)
    query_matrix = dedup.transform([q['fact'] for q in queries])
    ref_transposed = ref_matrix.T.tocsr()
    matrices = {}
    for config in configs:
        ng = (2,4) if config == 'char24' else (3,5)
        vec = vec_for(ng,120000)
        matrix = vec.fit_transform(facts)
        query_vectors = vec.transform([q['fact'] for q in queries])
        matrices[config] = (matrix,matrix.T.tocsr(),query_vectors)
    indices = {r['case_id']:i for i,r in enumerate(pool)}
    selections, diagnostics = {}, []
    for qi,query in enumerate(queries):
        qid = query['case_id']
        near = (query_matrix[qi] @ ref_transposed).tocsr()
        blocked = {int(j) for j,v in zip(near.indices,near.data) if v >= threshold}
        blocked.update(exact.get(normalized(query['fact']),set()))
        for config in configs:
            matrix, transposed, query_vectors = matrices[config]
            sims = (query_vectors[qi] @ transposed).tocsr()
            scores = dict(zip(map(int,sims.indices),map(float,sims.data)))
            local_blocked = blocked | {j for j,v in scores.items() if v >= threshold}
            if config == 'stored':
                order = [(indices[m['reference_id']],m['similarity']) for m in stored[qid]]
            else:
                order = sorted(scores.items(),key=lambda p:(-p[1],pool[p[0]]['case_id']))
            chosen = []
            for j,score in order:
                if score <= min_similarity or j in local_blocked:
                    continue
                if any(float((ref_matrix[j] @ ref_matrix[k].T)[0,0]) >= threshold or
                       float((matrix[j] @ matrix[k].T)[0,0]) >= threshold for k,_ in chosen):
                    continue
                chosen.append((j,float(score)))
                if len(chosen) == max_references:
                    break
            selections[(qid,config)] = chosen
            diagnostics.append({'case_id':qid,'method':config,'matched':len(chosen),
                'shortfall_reason':None if len(chosen)==max_references else 'insufficient_positive_nonduplicate_candidates'})
        if (qi+1)%10 == 0:
            print(f'Retrieved {qi+1}/{len(queries)} cases',flush=True)
        if not random_control:
            continue
        # One deterministic random list per query; k=1 is a prefix of k=2.
        # Uniform shuffle among pool entries, then reject near duplicates; never match sentence labels.
        rng = random.Random(int(sha([seed,qid,'random-control'])[:16],16))
        order = list(range(len(pool)))
        rng.shuffle(order)
        chosen = []
        for j in order:
            if j in blocked or any(float((ref_matrix[j] @ ref_matrix[k].T)[0,0]) >= threshold for k,_ in chosen):
                continue
            chosen.append((j,None))
            if len(chosen)==max_references:
                break
        selections[(qid,'random')] = chosen
        diagnostics.append({'case_id':qid,'method':'random','matched':len(chosen),
                            'shortfall_reason':None if len(chosen)==max_references else 'insufficient_nonduplicate_candidates'})
    return selections,diagnostics


def conditions(prompts,retrievals,ks,random_control):
    groups = {}
    methods = list(retrievals)+(['random'] if random_control else [])
    for prompt in prompts:
        for law in (False,True):
            group = f'{prompt}__'+('fact_law' if law else 'fact_only')
            groups[group] = {'prompt':prompt,'law':law,'method':'none','k':0}
        for method in methods:
            for k in ks:
                for law in (False,True):
                    group = f'{prompt}__{method}__k{k}__'+('fact_law_cases' if law else 'fact_cases')
                    groups[group] = {'prompt':prompt,'law':law,'method':method,'k':k}
    return groups


def reuse_successes(output,pilot,requests):
    if not (pilot/'manifest.json').exists():
        return 0
    old = read_rows(pilot/'requests.jsonl')
    assert sha(old) == read_json(pilot/'manifest.json')['requests_hash']
    cache = {}
    for item in old:
        path = pilot/'responses'/(sha([item['case_id'],item['model'],item['experiment']])+'.json')
        if not path.exists():
            continue
        record = read_json(path)
        if record['status'] != 'success' or record['request_hash'] != item['request_hash']:
            continue
        # Validate saved raw response; do not trust an edited pred_months alone.
        raw = record['attempts'][-1]['raw_response']
        if parse_prediction(json.loads(raw)) != record['pred_months']:
            raise ValueError('Cached parsed value does not match raw response')
        cache[(item['case_id'],item['model'],item['request_hash'])] = (path,record)
    count = 0
    for item in requests:
        hit = cache.get((item['case_id'],item['model'],item['request_hash']))
        if hit is None:
            continue
        path = output/'responses'/(sha([item['case_id'],item['model'],item['experiment']])+'.json')
        if path.exists():
            continue
        path.parent.mkdir(exist_ok=True)
        old_path,record = hit
        record = copy.deepcopy(record)
        record['experiment'] = item['experiment']
        record['reused_from'] = str(old_path.resolve())
        save(path,record)
        count += 1
    return count


def prepare(args):
    data,output = args.data,args.output
    if output.resolve() == data.resolve() or output.resolve() == args.pilot.resolve():
        raise ValueError('Use a separate output directory')
    names = ('dev_inputs.jsonl','dev_labels.jsonl','dev_references.jsonl','reference_pool.jsonl','data_report.json','dedup_tfidf.json')
    sources = {name:file_hash(data/name) for name in names}
    queries = sorted(read_rows(data/'dev_inputs.jsonl'),key=lambda q:q['case_id'])
    if not 1 <= args.n <= len(queries):
        raise ValueError(f'n must be 1..{len(queries)}; only dev is supported')
    # A full seeded permutation keeps subsets nested when n changes.
    selected = random.Random(args.seed).sample(queries,len(queries))[:args.n]
    ids = [q['case_id'] for q in selected]
    assert len(set(ids)) == args.n
    articles = {r['case_id']:r['relevant_articles'] for r in read_rows(data/'dev_labels.jsonl')}
    pool = sorted(read_rows(data/'reference_pool.jsonl'),key=lambda r:r['case_id'])
    stored = {r['case_id']:r['references'] for r in read_rows(data/'dev_references.jsonl')}
    groups = conditions(args.prompts,args.retrievals,args.ks,not args.no_random)
    config = {'schema':'dev-experiments-v1','source':str(data.resolve()),'source_sha256':sources,
        'sample_size':args.n,'case_ids':ids,'seed':args.seed,'model':args.model,'groups':groups,
        'retrievals':args.retrievals,'ks':args.ks,'prompts':{p:PROMPTS[p] for p in args.prompts},
        'near_threshold':args.near_threshold,'min_similarity':args.min_similarity,'no_web_tools':True}
    if args.model == QWEN_MODEL:
        config['endpoint'] = model_api(args.model)[0]
    output.mkdir(parents=True,exist_ok=True)
    if (output/'manifest.json').exists():
        manifest = read_json(output/'manifest.json')
        if any(manifest.get(k) != v for k,v in config.items()):
            raise ValueError('Plan changed; use a new output directory')
        requests = read_rows(output/'requests.jsonl')
        assert sha(requests) == manifest['requests_hash']
        done = []
        for path in (output/'responses').glob('*.json'):
            record = read_json(path)
            if record['status']=='success':
                done.append(record)
        report = read_json(output/'dry_run_report.json')
        report.update(remaining_request_identities=len(requests)-len(done),
            remaining_unique_payloads=len({r['request_hash'] for r in requests}-{r['request_hash'] for r in done}))
        save(output/'dry_run_report.json',report)
        print('Existing immutable plan verified:',len(requests),'requests; no API calls')
        return
    if any(output.iterdir()):
        raise ValueError('New output must be empty')
    selections,diagnostics = match_cases(selected,pool,stored,data,args.retrievals,args.seed,args.near_threshold,args.min_similarity)
    requests,reference_rows = [],[]
    for query in selected:
        for name,cfg in groups.items():
            chosen = selections[(query['case_id'],cfg['method'])][:cfg['k']] if cfg['k'] else []
            refs = [{k:pool[i][k] for k in ('case_id','fact','imprisonment')} for i,_ in chosen]
            base = 'fact_law' if cfg['law'] else 'fact_only'
            if cfg['k']:
                base = 'fact_law_cases' if cfg['law'] else 'fact_cases'
            request = build_request(query,articles[query['case_id']],refs,base,args.model)
            request['experiment'] = name
            if PROMPTS[cfg['prompt']]:
                request['payload']['messages'][0]['content'] += PROMPTS[cfg['prompt']]
                request['request_hash'] = sha(request['payload'])
            # Tools are absent, not merely discouraged in prose.
            assert 'tools' not in request['payload'] and 'tool_choice' not in request['payload']
            q = json.loads(request['payload']['messages'][1]['content'])['query']
            assert set(q) == ({'case_id','fact','oracle_relevant_articles'} if cfg['law'] else {'case_id','fact'})
            requests.append(request)
            if cfg['k']:
                reference_rows.append({'case_id':query['case_id'],'experiment':name,'requested_k':cfg['k'],
                    'references':[{'reference_id':pool[i]['case_id'],'similarity':score,'rank':rank+1} for rank,(i,score) in enumerate(chosen)],
                    'shortfall':len(chosen)<cfg['k']})
    assert all([r['case_id'] for r in requests if r['experiment']==g] == ids for g in groups)
    assert sources == {n:file_hash(data/n) for n in names}
    manifest = {**config,'requests_hash':sha(requests),'request_count':len(requests)}
    save(output/'manifest.json',manifest)
    save(output/'case_ids.json',ids)
    for name,rows in (('requests',requests),('references',reference_rows),('retrieval_diagnostics',diagnostics)):
        (output/(name+'.jsonl')).write_text(''.join(encoded(r)+'\n' for r in rows),encoding='utf-8')
    reused = reuse_successes(output,args.pilot,requests) if not args.no_reuse else 0
    cached_hashes = {read_json(p)['request_hash'] for p in (output/'responses').glob('*.json')}
    save(output/'dry_run_report.json',{'passed':True,'dev_cases':args.n,'conditions':len(groups),
        'request_identities':len(requests),'unique_payloads':len({r['request_hash'] for r in requests}),
        'reused_pilot_successes':reused,'remaining_request_identities':len(requests)-reused,
        'remaining_unique_payloads':len({r['request_hash'] for r in requests}-cached_hashes),
        'api_calls':0,'test_files_read':False,'query_fields_whitelisted':True,'no_tools':True,
        'same_cases_all_conditions':True,'source_files_unchanged':True,
        'reference_shortfalls':sum(r['shortfall'] for r in reference_rows)})
    print(f'Dry-run: {args.n} dev x {len(groups)} conditions = {len(requests)} identities; {reused} reused; zero API calls')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=('prepare','run'))
    parser.add_argument('--data',type=Path,default=Path('outputs/expanded'))
    parser.add_argument('--output',type=Path,default=Path('outputs/dev50'))
    parser.add_argument('--pilot',type=Path,default=Path('outputs/pilot20'))
    parser.add_argument('--n',type=int,default=50)
    parser.add_argument('--seed',type=int,default=42)
    parser.add_argument('--model',default='deepseek-flash')
    parser.add_argument('--prompts',nargs='+',choices=tuple(PROMPTS),default=['base','guided'])
    parser.add_argument('--retrievals',nargs='+',choices=('stored','char24'),default=['stored','char24'])
    parser.add_argument('--ks',nargs='+',type=int,choices=(1,2),default=[1,2])
    parser.add_argument('--no-random',action='store_true')
    parser.add_argument('--no-reuse',action='store_true')
    parser.add_argument('--near-threshold',type=float,default=.9)
    parser.add_argument('--min-similarity',type=float,default=0.)
    parser.add_argument('--max-new',type=int,default=1)
    parser.add_argument('--timeout',type=float,default=60)
    parser.add_argument('--retries',type=int,default=2)
    parser.add_argument('--retry-failed',action='store_true')
    args = parser.parse_args()
    if not 0 < args.near_threshold <= 1 or not 0 <= args.min_similarity < 1 or args.max_new < 1 or args.timeout <= 0 or not 0 <= args.retries <=5:
        parser.error('Invalid thresholds / runtime bounds')
    for attr in ('prompts','retrievals','ks'):
        if len(getattr(args,attr)) != len(set(getattr(args,attr))):
            parser.error('Repeated conditions are not allowed')
    if args.stage == 'prepare':
        prepare(args)
    else:
        manifest = read_json(args.output/'manifest.json')
        if manifest.get('schema') != 'dev-experiments-v1':
            raise ValueError('Not a dev experiment plan')
        lock = args.output/'runner.lock'
        fd = os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
        try:
            os.close(fd)
            execute(args.output,args.max_new,args.timeout,args.retries,args.retry_failed,
                    expected_requests=manifest['request_count'],reuse_payloads=True)
        finally:
            lock.unlink()


if __name__ == '__main__':
    main()
