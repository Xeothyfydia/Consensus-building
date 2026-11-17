"""Read catalog/user catalog and old route metadata; probe three zero-price aliases."""
import concurrent.futures
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import urllib.request
import urllib.error
import time

ROOT=Path(__file__).resolve().parent
ALIASES=[
'meta-llama/llama-3.1-8b-instruct:free','meta-llama/llama-3.2-1b-instruct:free','meta-llama/llama-3.2-3b-instruct:free',
'google/gemma-3-4b-it:free','google/gemma-3-12b-it:free','google/gemma-3n-e4b-it:free',
'qwen/qwen3-4b:free','qwen/qwen3-8b:free','qwen/qwen3-14b:free','qwen/qwen3-30b-a3b:free',
'mistralai/mistral-small-3.1-24b-instruct:free','nvidia/nemotron-3-nano-30b-a3b:free','openai/gpt-oss-20b:free',
'microsoft/phi-4-reasoning-plus:free','deepseek/deepseek-r1-0528-qwen3-8b:free','arcee-ai/trinity-mini:free',
'liquid/lfm-2.5-1.2b-instruct:free','stepfun/step-3.5-flash:free']

def get(url,key=None):
    req=urllib.request.Request(url,headers={'Authorization':'Bearer '+key} if key else {})
    try:
        with urllib.request.urlopen(req,timeout=25) as r:body=r.read()
        return json.loads(body),{'url':url,'http_status':200,'response_sha256':hashlib.sha256(body).hexdigest()}
    except urllib.error.HTTPError as e:
        try:error=json.loads(e.read(8000)).get('error',{}).get('message')
        except Exception:error=None
        return None,{'url':url,'http_status':e.code,'message':error}
    except Exception as e:return None,{'url':url,'error_type':type(e).__name__}

def endpoint(mid):
    obj,meta=get('https://openrouter.ai/api/v1/models/'+mid+'/endpoints')
    data=(obj or {}).get('data',{});routes=data.get('endpoints',[])
    return {'model_id':mid,'lookup':meta,'name':data.get('name'),'endpoint_count':len(routes),'endpoints':[{'provider_name':r.get('provider_name'),'pricing':r.get('pricing'),'status':r.get('status')} for r in routes]}

def main():
    key=os.environ['OPENROUTER_API_KEY']
    catalog,cmeta=get('https://openrouter.ai/api/v1/models');personal,pmeta=get('https://openrouter.ai/api/v1/models/user',key)
    cutoff=dt.datetime(2026,5,1,tzinfo=dt.timezone.utc).timestamp()
    def free_old(items):
        return [{k:m.get(k) for k in ['id','created','pricing']} for m in items if m.get('created',1e30)<cutoff and m.get('architecture',{}).get('output_modalities')==['text'] and all(float(m.get('pricing',{}).get(k,'1'))==0 for k in ['prompt','completion'])]
    rows=[]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(endpoint,ALIASES))
    result={'checked_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'catalog_lookup':cmeta,'catalog_model_count':len((catalog or {}).get('data',[])),'old_free_text_catalog_entries':free_old((catalog or {}).get('data',[])),'user_catalog_lookup':pmeta,'user_catalog_model_count':len((personal or {}).get('data',[])),'old_free_text_user_entries':free_old((personal or {}).get('data',[])),'old_alias_checks':rows,'inference_probes':[],'scope':'Bounded check of eighteen plausible historical free aliases, not proof that every possible alias is unavailable. Catalog created dates are route-listing dates, not training cutoffs. openrouter/free is a router, not a fixed historical model.'}
    for mid in ['meta-llama/llama-3.1-8b-instruct:free','qwen/qwen3-4b:free','google/gemma-3-4b-it:free']:
        body={'model':mid,'messages':[{'role':'user','content':'Reply OK.'}],'max_tokens':8,'provider':{'max_price':{'prompt':0,'completion':0},'allow_fallbacks':False}}
        request=urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
        probe={'model_id':mid,'paid_fallbacks_forbidden':True}
        try:
            with urllib.request.urlopen(request,timeout=25) as response:
                obj=json.load(response);probe.update(http_status=response.status,actual_model=obj.get('model'),usage=obj.get('usage'),content=obj['choices'][0]['message'].get('content'))
        except urllib.error.HTTPError as exc:
            try:er=json.loads(exc.read(10000)).get('error',{});meta=er.get('metadata',{})
            except Exception:er={};meta={}
            probe.update(http_status=exc.code,message=er.get('message'),limit_source=meta.get('limit_source'))
        except Exception as exc:probe['error_type']=type(exc).__name__
        result['inference_probes'].append(probe);print(probe,flush=True);time.sleep(1)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        base=list(pool.map(endpoint,[m.removesuffix(':free') for m in ALIASES]))
    result['base_id_endpoint_checks']=base
    result['zero_price_base_endpoints_found']=[{'model_id':r['model_id'],'endpoints':[e for e in r['endpoints'] if all(float((e.get('pricing') or {}).get(k,'1'))==0 for k in ['prompt','completion'])]} for r in base if any(all(float((e.get('pricing') or {}).get(k,'1'))==0 for k in ['prompt','completion']) for e in r['endpoints'])]
    filtered,fmeta=get('https://openrouter.ai/api/v1/models?max_price=0')
    result['filtered_catalog_lookup']=fmeta
    result['filtered_catalog_zero_price_text_ids']=[m['id'] for m in (filtered or {}).get('data',[]) if m.get('architecture',{}).get('output_modalities')==['text'] and all(float(m.get('pricing',{}).get(k,'1'))==0 for k in ['prompt','completion'])]
    (ROOT/'data/acquisition/older_free_route_investigation.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Old public catalog entries:',[m['id'] for m in result['old_free_text_catalog_entries']])
    print('Old personal catalog entries:',[m['id'] for m in result['old_free_text_user_entries']])
    print('Historical aliases with endpoints:',[(r['model_id'],r['endpoint_count']) for r in rows if r['endpoint_count']])

if __name__=='__main__':main()
