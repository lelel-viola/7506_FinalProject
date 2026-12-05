import json
import os
import unittest
from unittest.mock import patch

from final_test import MODEL, load_plan, prepare
from pilot20 import build_request, execute, read_json, save, sha
from score_final_test import score_final
from test_dev_experiments import fixture, jsonl, scratch


class FinalTestPlanTests(unittest.TestCase):
    def test_final_plan_uses_only_allowed_inputs_and_scores_test_labels(self):
        with scratch() as root:
            data = fixture(root)
            output = root/'final'
            output.mkdir()
            jsonl(data/'test_inputs.jsonl',[{'case_id':'t0','fact':'公交车上秘密窃取现金，随后向被害人退赔。'}])
            jsonl(data/'test_labels.jsonl',[{'case_id':'t0','relevant_articles':[264],
                                           'imprisonment':17,'debug_only':'QUERY_SENTINEL'}])
            report = read_json(data/'data_report.json')
            report['final_sizes'] = {'test':1,'dev':6,'reference_pool':8}
            save(data/'data_report.json',report)
            prepare(data,output)
            manifest,requests = load_plan(output)
            self.assertEqual(manifest['request_count'],4)
            self.assertTrue(all('QUERY_SENTINEL' not in json.dumps(r) for r in requests))
            for item in requests:
                body = json.loads(item['payload']['messages'][1]['content'])
                self.assertNotIn('imprisonment',body['query'])
                self.assertNotIn('tools',item['payload'])
                if item['uses_true_query_articles']:
                    self.assertEqual(body['query']['oracle_relevant_articles'],[264])
            raw = {'model':MODEL,'system_fingerprint':'mock',
                   'choices':[{'finish_reason':'stop','message':{'content':'{"pred_months":12}'}}]}
            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'mock-key'}), patch('urllib.request.urlopen') as call:
                call.return_value.__enter__.return_value.read.return_value = json.dumps(raw).encode()
                execute(output,4,60,0,expected_requests=4,expected_model=MODEL,stop_on_invalid=True)
                self.assertEqual(call.call_count,4)
            scores,comparisons = score_final(output)
            self.assertEqual(scores['all_conditions_common_n'],1)
            self.assertEqual(scores['backend_fingerprints'],{'mock':4})
            self.assertTrue(all(g['valid_only']['mae_months']==5 for g in scores['groups'].values()))
            self.assertEqual(comparisons[0]['kind'],'combined_vs_fact')
            self.assertEqual(comparisons[0]['metrics']['mae_months']['delta_b_minus_a'],0)

    def test_wrong_response_model_stops_before_next_request(self):
        with scratch() as out:
            requests = [build_request({'case_id':str(i),'fact':'案件事实'},[],[],'fact_only',MODEL)
                        for i in range(3)]
            jsonl(out/'requests.jsonl',requests)
            save(out/'manifest.json',{'requests_hash':sha(requests)})
            raw = {'model':MODEL,'choices':[{'finish_reason':'stop','message':{'content':'{"pred_months":12}'}}]}
            wrong_model = {**raw,'model':'another-model'}
            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'mock-key'}), patch('urllib.request.urlopen') as call:
                call.return_value.__enter__.return_value.read.side_effect = [
                    json.dumps(response).encode() for response in (raw,wrong_model)]
                with self.assertRaises(SystemExit):
                    execute(out,3,60,0,expected_requests=3,expected_model=MODEL,stop_on_invalid=True,
                            skip_invalid_predictions=True)
                with self.assertRaises(SystemExit):
                    execute(out,3,60,0,expected_requests=3,expected_model=MODEL,stop_on_invalid=True,
                            skip_invalid_predictions=True)
                self.assertEqual(call.call_count,2)
            results = {r['case_id']:r for r in (read_json(p) for p in (out/'responses').glob('*.json'))}
            self.assertEqual(results['0']['status'],'success')
            self.assertEqual(results['1']['status'],'invalid_output')
            self.assertNotIn('2',results)

    def test_resume_skips_saved_invalid_prediction_and_keeps_attempt(self):
        with scratch() as out:
            requests = [build_request({'case_id':str(i),'fact':'案件事实'},[],[],'fact_only',MODEL)
                        for i in range(2)]
            jsonl(out/'requests.jsonl',requests)
            save(out/'manifest.json',{'requests_hash':sha(requests)})
            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'mock-key'}), patch('urllib.request.urlopen') as call:
                read = call.return_value.__enter__.return_value.read
                read.side_effect = [
                    json.dumps({'model':MODEL,'choices':[{'finish_reason':'stop','message':{
                        'content':json.dumps({'pred_months':months})}}]}).encode()
                    for months in (144,12)
                ]
                with self.assertRaises(SystemExit):
                    execute(out,2,60,0,expected_requests=2,expected_model=MODEL,stop_on_invalid=True,
                            skip_invalid_predictions=True)
                self.assertEqual(call.call_count,1)
                failed_path = next((out/'responses').glob('*.json'))
                original = failed_path.read_bytes()
                execute(out,1,60,0,expected_requests=2,expected_model=MODEL,stop_on_invalid=True,
                        skip_invalid_predictions=True)
                self.assertEqual(call.call_count,2)
            self.assertEqual(failed_path.read_bytes(),original)
            results = {r['case_id']:r for r in (read_json(p) for p in (out/'responses').glob('*.json'))}
            self.assertEqual(results['0']['status'],'invalid_output')
            self.assertEqual(results['1']['status'],'success')


if __name__ == '__main__':
    unittest.main()
