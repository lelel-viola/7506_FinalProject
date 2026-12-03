import json
import os
import unittest
from unittest.mock import patch

from pilot20 import build_request, execute, file_hash, save, sha
from random_reference_test import FACT, RANDOM, SCHEMA, SIMILAR, choose_candidate, write_rows
from score_random_reference import score
from test_dev_experiments import scratch


class RandomReferenceTests(unittest.TestCase):
    def test_length_band_precedes_nearest_fallback(self):
        lengths = [100,106,112,140]
        self.assertEqual(choose_candidate('case',100,lengths,lambda i:i>0),(1,'within_10_percent'))
        self.assertEqual(choose_candidate('case',100,lengths,lambda i:i>1),(2,'nearest_available'))
        self.assertEqual(choose_candidate('case',100,lengths,lambda i:True),
                         choose_candidate('case',100,lengths,lambda i:True))

    def test_original_backend_gate_and_matched_scoring(self):
        with scratch() as root:
            out = root/'random'
            out.mkdir()
            ids = ['q0','q1']
            requests = [build_request({'case_id':i,'fact':'文本'},[],[],'fact_only','mock-model') for i in ids]
            for item in requests:
                item['experiment'] = RANDOM
            write_rows(out/'requests.jsonl',requests)
            write_rows(out/'references.jsonl',[])
            write_rows(out/'control_predictions.jsonl',[
                {'case_id':'q0',FACT:12,SIMILAR:10},{'case_id':'q1',FACT:24,SIMILAR:22}])
            write_rows(root/'test_labels.jsonl',[
                {'case_id':'q0','imprisonment':10},{'case_id':'q1','imprisonment':20}])
            save(out/'dry_run_report.json',{})
            save(out/'manifest.json',{'schema':SCHEMA,'model':'mock-model','backend_fingerprint':'original',
                 'request_count':2,'requests_hash':sha(requests),'case_ids':ids,
                 'test_labels_sha256':file_hash(root/'test_labels.jsonl'),
                 'control_predictions_sha256':file_hash(out/'control_predictions.jsonl'),
                 'references_sha256':file_hash(out/'references.jsonl'),
                 'bootstrap':{'seed':42,'repeats':100,'confidence':0.95}})

            def response(fingerprint,months):
                return json.dumps({'model':'mock-model','system_fingerprint':fingerprint,
                    'choices':[{'finish_reason':'stop','message':{'content':json.dumps({'pred_months':months})}}]}).encode()

            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'mock-key'}), patch('urllib.request.urlopen') as call:
                call.return_value.__enter__.return_value.read.side_effect = [
                    response('different',11),response('original',11),response('original',23)]
                with self.assertRaises(SystemExit):
                    execute(out,2,60,0,expected_requests=2,expected_model='mock-model',
                            expected_fingerprint='original',stop_on_invalid=True)
                self.assertEqual(call.call_count,1)
                execute(out,2,60,0,retry_failed=True,expected_requests=2,expected_model='mock-model',
                        expected_fingerprint='original',stop_on_invalid=True)
                self.assertEqual(call.call_count,3)
            result,pairs = score(out,root)
            self.assertEqual(result['all_conditions_common_n'],2)
            self.assertEqual(result['groups'][RANDOM]['on_common_cases']['mae_months'],2.0)
            self.assertEqual(pairs[0]['kind'],'similar_vs_random')
            self.assertEqual(pairs[0]['metrics']['mae_months']['ci95'],[-1.0,-1.0])


if __name__ == '__main__':
    unittest.main()
