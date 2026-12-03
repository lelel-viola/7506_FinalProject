import json
import io
import os
from pathlib import Path
import shutil
import uuid
from contextlib import contextmanager, redirect_stderr
import unittest
from unittest.mock import patch

from pilot20 import build_request, execute, parse_prediction, read_json, save, sha
from score_pilot20 import metrics
from diagnose_deepseek import diagnose


@contextmanager
def scratch():
    parent = Path(__file__).resolve().parent/'outputs'/'pilot20'
    parent.mkdir(parents=True,exist_ok=True)
    out = parent/('checks_'+uuid.uuid4().hex)
    out.mkdir()
    try:
        yield out
    finally:
        assert out.resolve().parent == parent.resolve()
        shutil.rmtree(out)


class PilotTests(unittest.TestCase):
    def test_diagnostic_omits_key_for_control_request(self):
        import urllib.error
        with scratch() as out:
            save(out/'manifest.json',{'model':'mock-model'})
            error = urllib.error.HTTPError('https://api.deepseek.com/models',401,'Unauthorized',{},io.BytesIO(b'{"error":"unauthorized"}'))
            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'mock-secret'}), patch('socket.getaddrinfo',return_value=[]), patch('urllib.request.build_opener') as factory:
                factory.return_value.open.side_effect = error
                diagnose(out,no_proxy=True,public=True)
                request = factory.return_value.open.call_args.args[0]
                self.assertFalse(request.has_header('Authorization'))
            report = read_json(out/'api_diagnostic_direct_public.json')
            self.assertEqual(report['http_status'],401)
            self.assertNotIn('mock-secret',json.dumps(report))

    def test_strict_prediction(self):
        for content in ('{"pred_months":true}','{"pred_months":12.0}','{"pred_months":0}',
                        '{"pred_months":121}','{"pred_months":12,"explanation":"x"}',
                        '{"pred_months":1,"pred_months":2}'):
            with self.assertRaises(ValueError):
                parse_prediction({'choices':[{'finish_reason':'stop','message':{'content':content}}]})
        self.assertEqual(parse_prediction({'choices':[{'finish_reason':'stop','message':{'content':'{"pred_months":12}'}}]}),12)

    def test_prompt_whitelist(self):
        query = {'case_id':'a','fact':'案情','imprisonment':98765,'accusation':['SECRET']}
        item = build_request(query,[264],[{'fact':'参考事实','imprisonment':6}],'fact_law_cases','model')
        text = item['payload']['messages'][1]['content']
        self.assertNotIn('98765',text)
        self.assertNotIn('SECRET',text)
        self.assertEqual(json.loads(text)['query']['oracle_relevant_articles'],[264])

    def test_metric_boundaries(self):
        m = metrics({'a':4,'b':9},{'a':1,'b':3},['a','b'])
        self.assertEqual(m,{'n':2,'mae_months':4.5,'within_3':0.5,'within_6':1.0})
        self.assertIsNone(metrics({}, {}, [])['mae_months'])

    def test_missing_key_never_calls_network(self):
        parent = Path(__file__).resolve().parent/'outputs'/'pilot20'
        parent.mkdir(parents=True,exist_ok=True)
        with scratch() as tmp:
            out = Path(tmp)
            self.assertEqual(out.resolve().parent,parent.resolve())
            items = [{'case_id':str(i),'payload':{}} for i in range(80)]
            save(out/'manifest.json',{'requests_hash':sha(items)})
            (out/'requests.jsonl').write_text(''.join(json.dumps(i)+'\n' for i in items),encoding='utf-8')
            with patch.dict(os.environ,{},clear=True), patch('urllib.request.urlopen') as call:
                with self.assertRaises(SystemExit):
                    execute(out,1,60,2)
                call.assert_not_called()
            self.assertEqual(read_json(out/'run_status.json')['api_calls_this_run'],0)

    def test_resume_skips_paid_successes(self):
        parent = Path(__file__).resolve().parent/'outputs'/'pilot20'
        parent.mkdir(parents=True,exist_ok=True)
        with scratch() as tmp:
            out = Path(tmp)
            self.assertEqual(out.resolve().parent,parent.resolve())
            items = [build_request({'case_id':str(i),'fact':'案情'},[],[], 'fact_only','mock-model') for i in range(80)]
            save(out/'manifest.json',{'requests_hash':sha(items)})
            (out/'requests.jsonl').write_text(''.join(json.dumps(i)+'\n' for i in items),encoding='utf-8')
            response = {'model':'mock-model','usage':{'total_tokens':20},'choices':[{'finish_reason':'stop','message':{'content':'{"pred_months":12}'}}]}
            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'mock-key'}), patch('urllib.request.urlopen') as call:
                call.return_value.__enter__.return_value.read.return_value = json.dumps(response).encode()
                execute(out,1,60,0)
                execute(out,1,60,0)
                self.assertEqual(call.call_count,2)
                self.assertEqual(len(list((out/'responses').glob('*.json'))),2)

    def test_existing_failure_blocks_next_group(self):
        with scratch() as out:
            items = [build_request({'case_id':str(i),'fact':'案情'},[],[],'fact_only','mock-model') for i in range(80)]
            save(out/'manifest.json',{'requests_hash':sha(items)})
            (out/'requests.jsonl').write_text(''.join(json.dumps(i)+'\n' for i in items),encoding='utf-8')
            (out/'responses').mkdir()
            save(out/'responses'/(sha(['0','mock-model','fact_only'])+'.json'),{
                'request_hash':items[0]['request_hash'],'status':'http_error','attempts':[]})
            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'mock-key'}), patch('urllib.request.urlopen') as call:
                with self.assertRaises(SystemExit):
                    execute(out,1,60,0)
                call.assert_not_called()

    def test_locked_progress_file_does_not_stop_saved_predictions(self):
        with scratch() as out:
            items = [build_request({'case_id':str(i),'fact':'案情'},[],[],'fact_only','mock-model') for i in range(2)]
            save(out/'manifest.json',{'requests_hash':sha(items)})
            (out/'requests.jsonl').write_text(''.join(json.dumps(i)+'\n' for i in items),encoding='utf-8')
            raw = {'choices':[{'finish_reason':'stop','message':{'content':'{"pred_months":12}'}}]}
            real_replace = os.replace

            def replace_with_locked_status(source, destination):
                if Path(destination).name == 'run_status.json':
                    raise PermissionError('simulated Windows sharing failure')
                return real_replace(source, destination)

            stderr = io.StringIO()
            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'mock-key'}), patch('urllib.request.urlopen') as call, \
                    patch('pilot20.os.replace', side_effect=replace_with_locked_status), \
                    patch('pilot20.time.sleep'), redirect_stderr(stderr):
                call.return_value.__enter__.return_value.read.return_value = json.dumps(raw).encode()
                execute(out,2,60,0,expected_requests=2)
                execute(out,2,60,0,expected_requests=2)
                self.assertEqual(call.call_count,2)
            responses = list((out/'responses').glob('*.json'))
            self.assertEqual(len(responses),2)
            self.assertTrue(all(read_json(path)['status']=='success' for path in responses))
            self.assertIn('could not update run_status.json',stderr.getvalue())

    def test_atomic_save_retries_replacement_after_permission_error(self):
        with scratch() as out:
            path = out/'result.json'
            replace = os.replace
            locked = iter((True,True,False))

            def replace_after_unlock(source,destination):
                if next(locked):
                    raise PermissionError('locked')
                replace(source,destination)

            with patch('pilot20.os.replace',side_effect=replace_after_unlock) as mock_replace, patch('pilot20.time.sleep'):
                save(path,{'status':'success'})
                self.assertEqual(mock_replace.call_count,3)
            self.assertEqual(read_json(path),{'status':'success'})
            self.assertFalse(path.with_suffix('.json.tmp').exists())

    def test_resume_recovers_verified_response_before_sending(self):
        with scratch() as out:
            item = build_request({'case_id':'a','fact':'案情'},[],[],'fact_only','mock-model')
            save(out/'manifest.json',{'requests_hash':sha([item])})
            (out/'requests.jsonl').write_text(json.dumps(item)+'\n',encoding='utf-8')
            responses = out/'responses'
            responses.mkdir()
            path = responses/(sha(['a','mock-model','fact_only'])+'.json')
            temp = path.with_suffix('.json.tmp')
            identity = {field:item[field] for field in ('case_id','model','experiment','request_hash')}
            save(path,{**identity,'status':'in_flight','pred_months':None,'attempts':[]})
            raw = {'model':'mock-model','choices':[{'finish_reason':'stop','message':{'content':'{"pred_months":12}'}}]}
            successful = {**identity,'status':'success','pred_months':12,
                          'attempts':[{'http_status':200,'raw_response':json.dumps(raw)}]}
            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'mock-key'}), patch('urllib.request.urlopen') as call:
                save(temp,{**successful,'pred_months':11})
                with self.assertRaises(SystemExit):
                    execute(out,1,60,0,expected_requests=1,expected_model='mock-model')
                self.assertEqual(read_json(path)['status'],'in_flight')
                save(temp,successful)
                execute(out,1,60,0,expected_requests=1,expected_model='mock-model')
                call.assert_not_called()
            self.assertEqual(read_json(path),successful)
            self.assertFalse(temp.exists())

    def test_explicit_retry_after_tls_handshake_timeout(self):
        with scratch() as out:
            item = build_request({'case_id':'a','fact':'案情'},[],[],'fact_only','mock-model')
            save(out/'manifest.json',{'requests_hash':sha([item])})
            (out/'requests.jsonl').write_text(json.dumps(item)+'\n',encoding='utf-8')
            path = out/'responses'/(sha(['a','mock-model','fact_only'])+'.json')
            raw = {'choices':[{'finish_reason':'stop','message':{'content':'{"pred_months":12}'}}]}
            handshake_error = '<urlopen error _ssl.c:993: The handshake operation timed out>'
            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'mock-key'}), patch('urllib.request.urlopen') as call:
                call.side_effect = TimeoutError(handshake_error)
                with self.assertRaises(SystemExit):
                    execute(out,1,60,0,expected_requests=1)
                failed = read_json(path)
                self.assertEqual(failed['status'],'uncertain')
                with self.assertRaisesRegex(SystemExit,'Use --retry-failed'):
                    execute(out,1,60,0,expected_requests=1)

                ambiguous = {**failed,'attempts':[{'error':'The read operation timed out'}]}
                save(path,ambiguous)
                with self.assertRaisesRegex(SystemExit,'no automatic resend'):
                    execute(out,1,60,0,retry_failed=True,expected_requests=1)
                self.assertEqual(call.call_count,1)

                save(path,failed)
                call.side_effect = None
                call.return_value.__enter__.return_value.read.return_value = json.dumps(raw).encode()
                execute(out,1,60,0,retry_failed=True,expected_requests=1)
                self.assertEqual(call.call_count,2)
            completed = read_json(path)
            self.assertEqual(completed['status'],'success')
            self.assertEqual(len(completed['attempts']),2)
            self.assertEqual(completed['attempts'][0],failed['attempts'][0])

    def test_explicit_skip_preserves_uncertain_response_and_runs_next_case(self):
        with scratch() as out:
            items = [build_request({'case_id':str(i),'fact':'案情'},[],[],'fact_only','mock-model') for i in range(3)]
            save(out/'manifest.json',{'requests_hash':sha(items)})
            (out/'requests.jsonl').write_text(''.join(json.dumps(i)+'\n' for i in items),encoding='utf-8')
            responses = out/'responses'
            responses.mkdir()
            for index in (0,2):
                item = items[index]
                identity = {key:item[key] for key in ('case_id','model','experiment','request_hash')}
                path = responses/(sha([item['case_id'],item['model'],item['experiment']])+'.json')
                save(path,{**identity,'status':'uncertain','pred_months':None,
                           'attempts':[{'error':'The read operation timed out'}]})
            skipped = responses/(sha(['0','mock-model','fact_only'])+'.json')
            original = skipped.read_bytes()
            raw = {'choices':[{'finish_reason':'stop','message':{'content':'{"pred_months":12}'}}]}
            with patch.dict(os.environ,{'DEEPSEEK_API_KEY':'mock-key'}), patch('urllib.request.urlopen') as call:
                call.return_value.__enter__.return_value.read.return_value = json.dumps(raw).encode()
                with self.assertRaisesRegex(SystemExit,'no automatic resend'):
                    execute(out,3,60,0,expected_requests=3,skip_uncertain_cases={'0'})
                call.assert_called_once()
                body = json.loads(call.call_args.args[0].data)
                self.assertEqual(json.loads(body['messages'][1]['content'])['query']['case_id'],'1')
            self.assertEqual(skipped.read_bytes(),original)
            self.assertEqual(read_json(responses/(sha(['1','mock-model','fact_only'])+'.json'))['status'],'success')


if __name__ == '__main__':
    unittest.main()
