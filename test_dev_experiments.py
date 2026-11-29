import json
import os
from pathlib import Path
import shutil
import uuid
from contextlib import contextmanager
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from dev_experiments import conditions, prepare, vec_for
from pilot20 import build_request, encoded, execute, file_hash, parse_prediction, read_json, read_rows, save, sha
from score_dev_experiments import paired_bootstrap, score


@contextmanager
def scratch():
    parent = Path(__file__).resolve().parent/'outputs'
    root = parent/('dev_checks_'+uuid.uuid4().hex)
    root.mkdir(parents=True)
    try:
        yield root
    finally:
        assert root.resolve().parent == parent.resolve()
        shutil.rmtree(root)


def jsonl(path,rows):
    path.write_text(''.join(encoded(r)+'\n' for r in rows),encoding='utf-8')


def fixture(root):
    data = root/'data'
    data.mkdir()
    qs = [{'case_id':f'q{i}','fact':f'案件{i}：商场秘密偷走手机后退赔谅解，自首。'+str(i)*12} for i in range(6)]
    refs = [{'case_id':f'r{i}','fact':f'参考{i}：公交车上窃取现金，追回赃物。'+str(i)*10,'imprisonment':i+1} for i in range(8)]
    jsonl(data/'dev_inputs.jsonl',qs)
    jsonl(data/'dev_labels.jsonl',[{'case_id':q['case_id'],'relevant_articles':[264],'imprisonment':10} for q in qs])
    jsonl(data/'reference_pool.jsonl',refs)
    jsonl(data/'dev_references.jsonl',[{'case_id':q['case_id'],'references':[
        {'reference_id':'r0','similarity':.2,'rank':1},{'reference_id':'r1','similarity':.1,'rank':2}]} for q in qs])
    v = vec_for((3,5),120000)
    v.fit([r['fact'] for r in qs+refs])
    save(data/'dedup_tfidf.json',{'vocabulary':{k:int(x) for k,x in v.vocabulary_.items()},'idf':v.idf_.tolist()})
    save(data/'data_report.json',{'parameters':{'ngram_min':3,'ngram_max':5,'max_features':120000,'near_threshold':.9}})
    return data


class DevTests(unittest.TestCase):
    def test_factorial_conditions_no_redundant_baseline(self):
        groups = conditions(['base','guided'],['stored','char24'],[1,2],True)
        self.assertEqual(len(groups),28)
        self.assertEqual(sum(c['method']=='none' for c in groups.values()),4)

    def test_paired_ci_known_difference_and_missing(self):
        ids = ['a','b','c']
        r = paired_bootstrap(dict.fromkeys(ids,12),dict.fromkeys(ids,10),dict.fromkeys(ids,10),ids,100,42)
        self.assertEqual(r['metrics']['mae_months']['ci95'],[-2.,-2.])
        self.assertEqual(r['metrics']['mae_months']['delta_b_minus_a'],-2.)
        self.assertIsNone(paired_bootstrap({}, {}, {}, [])['metrics'])
        self.assertIsNone(paired_bootstrap({'a':1},{'a':2},{'a':1},['a'])['metrics']['mae_months']['ci95'])

    def test_prepare_deterministic_nested_refs_and_isolation(self):
        with scratch() as root:
            data = fixture(root)
            args = SimpleNamespace(data=data,output=root/'plan',pilot=root/'no-pilot',n=3,seed=42,model='mock',
                prompts=['base','guided'],retrievals=['stored','char24'],ks=[1,2],no_random=False,
                near_threshold=.9,min_similarity=0.,no_reuse=True)
            prepare(args)
            original = (args.output/'requests.jsonl').read_bytes()
            prepare(args)
            self.assertEqual(original,(args.output/'requests.jsonl').read_bytes())
            requests = read_rows(args.output/'requests.jsonl')
            self.assertEqual(len(requests),84)
            by_pair = {}
            groups = read_json(args.output/'manifest.json')['groups']
            for item in requests:
                self.assertNotIn('tools',item['payload'])
                body = json.loads(item['payload']['messages'][1]['content'])
                self.assertNotIn('imprisonment',body['query'])
                cfg = groups[item['experiment']]
                if cfg['k']:
                    by_pair[(item['case_id'],cfg['prompt'],cfg['method'],cfg['law'],cfg['k'])] = body['reference_cases']
            for key,value in by_pair.items():
                if key[-1]==1:
                    self.assertEqual(value,by_pair[key[:-1]+(2,)][:1])
            # Changing non-input query labels cannot change payloads/retrieval choices.
            labels = read_rows(data/'dev_labels.jsonl')
            for r in labels:
                r['imprisonment'] = -987654321
                r['accusation'] = ['SECRET']
            jsonl(data/'dev_labels.jsonl',labels)
            args.output = root/'altered-labels-plan'
            prepare(args)
            self.assertEqual(original,(args.output/'requests.jsonl').read_bytes())

    def test_offline_score_uses_pairwise_valid_cases(self):
        with scratch() as root:
            data = fixture(root)
            out = root/'score'
            out.mkdir()
            groups = conditions(['base'],[],[],False)
            items = []
            for i in range(3):
                for group,cfg in groups.items():
                    r = build_request({'case_id':f'q{i}','fact':'案情'},[264],[], 'fact_law' if cfg['law'] else 'fact_only','mock')
                    r['experiment'] = group
                    items.append(r)
            save(out/'manifest.json',{'schema':'dev-experiments-v1','source':str(data),'source_sha256':{
                n:file_hash(data/n) for n in ('dev_labels.jsonl','reference_pool.jsonl')},
                'case_ids':['q0','q1','q2'],'sample_size':3,'groups':groups,'model':'mock',
                'requests_hash':sha(items),'request_count':6})
            jsonl(out/'requests.jsonl',items)
            jsonl(out/'references.jsonl',[])
            (out/'responses').mkdir()
            for item in items:
                if item['case_id']=='q2' and item['experiment']=='base__fact_only':
                    continue
                save(out/'responses'/(sha([item['case_id'],'mock',item['experiment']])+'.json'),{
                    **{k:item[k] for k in ('case_id','experiment','model','request_hash')},
                    'status':'success','pred_months':12 if item['experiment']=='base__fact_only' else 10})
            report,pairs = score(out,100,42)
            self.assertEqual(report['all_conditions_common_n'],2)
            pair = next(p for p in pairs if p['kind']=='law')
            self.assertEqual(pair['n'],2)
            self.assertEqual(pair['metrics']['mae_months']['ci95'],[-2.,-2.])

    def test_response_tools_rejected(self):
        with self.assertRaises(ValueError):
            parse_prediction({'choices':[{'finish_reason':'stop','message':{
                'content':'{"pred_months":12}','server_tool_calls':[{'type':'deepseek_web_search'}]}}]})

    def test_generic_runner_reuses_identical_payload(self):
        with scratch() as out:
            first = build_request({'case_id':'a','fact':'事实'},[],[],'fact_only','mock')
            second = dict(first,experiment='another-condition')
            third = build_request({'case_id':'b','fact':'事实'},[],[],'fact_only','mock')
            items = [first,second,third]
            save(out/'manifest.json',{'requests_hash':sha(items)})
            jsonl(out/'requests.jsonl',items)
            raw = {'choices':[{'finish_reason':'stop','message':{'content':'{"pred_months":12}'}}]}
            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'mock-key'}), patch('urllib.request.urlopen') as call:
                call.return_value.__enter__.return_value.read.return_value = json.dumps(raw).encode()
                execute(out,3,60,0,expected_requests=3,reuse_payloads=True)
                self.assertEqual(call.call_count,2)
            self.assertEqual(len(list((out/'responses').glob('*.json'))),3)
            cached = read_json(out/'responses'/(sha(['a','mock','another-condition'])+'.json'))
            self.assertIn('reused_from',cached)


if __name__=='__main__':
    unittest.main()
