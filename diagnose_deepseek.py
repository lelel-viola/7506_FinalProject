"""GET /models only: diagnose authentication, network route and available model IDs."""
import argparse
import json
import os
import socket
from pathlib import Path
import urllib.error
import urllib.parse
import urllib.request

from pilot20 import QWEN_MODEL, model_api, read_json, save


def diagnose(output, no_proxy=False, public=False, v1=False):
    manifest = output/'manifest.json'
    model = read_json(manifest)['model'] if manifest.exists() else 'deepseek-flash'
    endpoint, key_name = model_api(model)
    base_url = endpoint.removesuffix('/chat/completions')
    if v1 and model != QWEN_MODEL:
        base_url += '/v1'
    raw_key = os.environ.get(key_name,'')
    key = raw_key.strip()
    report = {'endpoint':base_url+'/models', 'generation_requests':0,
              'authorization_sent':not public,
              'route':'direct' if no_proxy else 'system_proxy',
              'proxy_hosts':{k:urllib.parse.urlparse(v).hostname for k,v in urllib.request.getproxies().items() if k in ('http','https','all')}}
    if not public:
        report['key_checks'] = {'length':len(key),'starts_with_sk':key.startswith('sk-'),
                                'ascii':key.isascii(),'contains_whitespace':any(c.isspace() for c in key)}
    try:
        hostname = urllib.parse.urlparse(base_url).hostname
        report['dns_addresses'] = sorted({a[4][0] for a in socket.getaddrinfo(hostname,443)})
    except OSError as exc:
        report['dns_error'] = str(exc)
    if not public and not key:
        report['status'] = 'missing_key'
    elif not public and (not key.isascii() or any(c.isspace() for c in key)):
        report['status'] = 'invalid_key_characters'
    else:
        headers = {'Accept':'application/json','User-Agent':'CAIL-Pilot20/1.0'}
        if not public:
            headers['Authorization'] = 'Bearer '+key
        request = urllib.request.Request(report['endpoint'],headers=headers)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({})) if no_proxy else urllib.request.build_opener()
        try:
            with opener.open(request,timeout=30) as response:
                body = response.read().decode('utf-8')
                report.update(status='success',http_status=response.status,
                              available_models=[m['id'] for m in json.loads(body)['data']])
                report['configured_model'] = model
                report['configured_model_available'] = model in report['available_models']
        except urllib.error.HTTPError as exc:
            body = exc.read().decode('utf-8',errors='replace')
            report.update(status='http_error',http_status=exc.code,
                          body=(body.replace(key,'[REDACTED]') if key else body)[:3000],
                          headers={k:v for k,v in exc.headers.items() if k.lower() in ('content-type','server','via','x-request-id','request-id')})
        except (OSError,ValueError,KeyError) as exc:
            report.update(status='connection_or_format_error',error=str(exc).replace(key,'[REDACTED]') if key else str(exc))
    suffix = ('_direct' if no_proxy else '') + ('_public' if public else '') + ('_v1' if v1 else '')
    save(output/('api_diagnostic'+suffix+'.json'), report)
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('outputs/pilot20'))
    parser.add_argument('--no-proxy',action='store_true',help='Explicitly ignore system/environment proxies for this diagnostic only')
    parser.add_argument('--public',action='store_true',help='Omit Authorization to distinguish routing failures from key-related errors')
    parser.add_argument('--v1',action='store_true',help='Use the alternate DeepSeek /v1/models path')
    parser.add_argument('--compare',action='store_true',help='Run direct GET /models without and with Authorization in the same process')
    args = parser.parse_args()
    if args.compare:
        diagnose(args.output,True,True,args.v1)
        diagnose(args.output,True,False,args.v1)
    else:
        diagnose(args.output,args.no_proxy,args.public,args.v1)
