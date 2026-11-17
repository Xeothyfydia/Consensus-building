"""Read-only paid-model pricing research. Never sends an inference request."""
import datetime as dt
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT=Path(__file__).resolve().parent
CANDIDATES=[
 {'model_id':'meta-llama/llama-3.1-8b-instruct','catalog_id':'meta-llama/llama-3.1-8b-instruct','release_date':'2024-07-23','documented_cutoff':'December 2023, pretraining','primary_sources':['https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct']},
 {'model_id':'google/gemma-3-12b-it','catalog_id':'google/gemma-3-12b-it','release_date':'2025-03-12','documented_cutoff':'August 2024, training-data knowledge cutoff','primary_sources':['https://ai.google.dev/gemma/docs/core/model_card_3','https://blog.google/innovation-and-ai/technology/developers-tools/gemma-3/']},
 {'model_id':'nvidia/nemotron-3-nano-30b-a3b','catalog_id':'nvidia/nemotron-3-nano-30b-a3b','release_date':'2025-12-15','documented_cutoff':'June 25, 2025 pretraining; November 28, 2025 post-training','primary_sources':['https://huggingface.co/nvidia/NVIDIA-Nemotron-3-Nano-30B-A3B-BF16'],'distinct_from_previously_tested_model':'This is text-only Nano, not Nano Omni or 3.5 Lightning.'},
 {'model_id':'openai/gpt-4.1-mini-2025-04-14','catalog_id':'openai/gpt-4.1-mini','release_date':'2025-04-14','documented_cutoff':'June 1, 2024 knowledge cutoff','primary_sources':['https://developers.openai.com/api/docs/models/gpt-4.1-mini'],'snapshot_note':'Dated ID returns provider endpoint metadata; not inference-tested.'},
]

def get(url):
    with urllib.request.urlopen(url,timeout=30) as response:body=response.read()
    return json.loads(body),{'url':url,'http_status':200,'payload_sha256':hashlib.sha256(body).hexdigest()}

def main():
    catalog,cmeta=get('https://openrouter.ai/api/v1/models');models={m['id']:m for m in catalog['data']};rows=[]
    for c in CANDIDATES:
        m=models[c['catalog_id']];obj,meta=get('https://openrouter.ai/api/v1/models/'+c['model_id']+'/endpoints')
        endpoints=obj['data'].get('endpoints',[])
        if not endpoints:raise RuntimeError('No provider metadata for '+c['model_id'])
        inp=float(m['pricing']['prompt'])*1000000;out=float(m['pricing']['completion'])*1000000
        cost=(10000*float(m['pricing']['prompt'])+2000*float(m['pricing']['completion']))
        rows.append({**c,'catalog_pricing':m['pricing'],'quoted_usd_per_million_input_tokens':round(inp,8),'quoted_usd_per_million_output_tokens':round(out,8),'endpoint_lookup':meta,'endpoints':[{'provider_name':e.get('provider_name'),'endpoint_name':e.get('name'),'status':e.get('status'),'pricing':e.get('pricing'),'quantization':e.get('quantization')} for e in endpoints],'example_cost_10000_input_2000_billable_output_tokens_per_call':round(cost,8),'example_cost_100_events_two_calls_each':round(cost*200,8),'example_cost_six_checkpoints_two_calls_each':round(cost*12,8),'inference_tested':False,'hosted_weight_identity_attested':False})
    result={'checked_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'catalog_lookup':cmeta,'models':rows,'cost_assumptions':{'input_tokens_per_call':10000,'billable_output_tokens_per_call':2000,'calls_per_event_or_checkpoint':2,'additional_costs_not_included':['Extra synthesis/search-plan calls','Retries','Higher output/reasoning usage','Provider/routing price differences','Taxes or credit-purchase fees']},'all_four_six_checkpoint_cost_estimate_usd':round(sum(r['example_cost_six_checkpoints_two_calls_each'] for r in rows),8),'paid_inference_requests_sent':0,'authorization_note':'Research only. Prior free-only authorization does not authorize paid inference.'}
    (ROOT/'data/acquisition/cheap_paid_models_2026-11-17.json').write_text(json.dumps(result,indent=2)+'\n')
    print([(r['model_id'],r['quoted_usd_per_million_input_tokens'],r['quoted_usd_per_million_output_tokens'],r['example_cost_100_events_two_calls_each']) for r in rows])
    print('Six checkpoints, all four:',result['all_four_six_checkpoint_cost_estimate_usd'])

if __name__=='__main__':main()
