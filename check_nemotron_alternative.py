"""Verify a historical model candidate and make one bounded free health request."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import urllib.request
import urllib.error

ROOT=Path(__file__).resolve().parent
MODEL='nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free'
HF='nvidia/Nemotron-3-Nano-Omni-30B-A3B-Reasoning-BF16'
SHA='24e67ea000b7c2837fc8f9488aa2008524fac8ba'

def get(url):
    with urllib.request.urlopen(url,timeout=30) as f:return f.read()

def main():
    card_url=f'https://huggingface.co/{HF}/raw/{SHA}/README.md'
    card=get(card_url)
    endpoints=json.loads(get('https://openrouter.ai/api/v1/models/'+MODEL+'/endpoints'))['data']
    routes=endpoints.get('endpoints',[])
    if not routes or any(float(r['pricing'][k])!=0 for r in routes for k in ['prompt','completion']):
        raise RuntimeError('Free route not established; refusing request')
    result={'checked_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'model_id':MODEL,
      'historical_model_card_url':card_url,'historical_model_card_commit':SHA,
      'historical_model_card_commit_date':'2026-05-08T16:38:08.000Z','historical_model_card_sha256':hashlib.sha256(card).hexdigest(),
      'developer_reported_training_data_collection_period':'2019–2025','exact_training_completion_date':'not stated',
      'developer_reported_release_date':'2026-04-28','simulated_forecast_date':'2026-05-10',
      'total_parameters_note':'30B-A3B model family; current card lists 31B total including multimodal components, about 3B active.',
      'endpoint_metadata':endpoints,'historical_serving_checkpoint_attested':False,
      'limitations':['Data-collection years are not an exact date for all pretraining, synthetic-teacher knowledge and post-training.','Pinning the Hugging Face revision can support a reproducible local run; OpenRouter metadata alone does not attest to that exact revision.','Do not copy the separate text-only Nemotron 3 Nano cutoff into this Omni model record.']}
    assert '2019–2025' in card.decode() and '04/28/2026' in card.decode()
    key=os.environ['OPENROUTER_API_KEY']
    body={'model':MODEL,'messages':[{'role':'user','content':'Reply with OK.'}],'max_tokens':256,'reasoning':{'effort':'low','exclude':True},'provider':{'max_price':{'prompt':0,'completion':0},'allow_fallbacks':False}}
    request=urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(request,timeout=60) as response:
            obj=json.load(response)
            result['health_check']={'http_status':response.status,'actual_model':obj.get('model'),'usage':obj.get('usage'),'content':obj['choices'][0]['message'].get('content'),'finish_reason':obj['choices'][0].get('finish_reason')}
    except urllib.error.HTTPError as exc:
        try:error=json.loads(exc.read(16000)).get('error',{})
        except Exception:error={}
        meta=error.get('metadata',{})
        result['health_check']={'http_status':exc.code,'message':error.get('message'),'limit_source':meta.get('limit_source'),'provider_name':meta.get('provider_name')}
    except Exception as exc:result['health_check']={'error_type':type(exc).__name__}
    path=ROOT/'data/acquisition/nemotron_alternative_check.json'
    path.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result['health_check'],indent=2))

if __name__=='__main__':main()
