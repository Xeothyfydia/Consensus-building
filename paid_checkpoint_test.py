"""Authorized low-cost four-model run with durable reservation accounting."""
import hashlib
import json
import math
import os
from pathlib import Path
import re
import time
import urllib.request
import urllib.error
import pilot
from checkpoint_forecasts import prepare
from short_forecast_prompt import SYSTEM
from three_model_flat_test import validate_flat

ROOT=pilot.ROOT
OUT=ROOT/'runs/nrsc-paid-four-models-2026-11-17'
CAP_USD=.50
MAX_OUTPUT=2048
MODELS=[
 {'id':'meta-llama/llama-3.1-8b-instruct','slug':'llama31','provider':'deepinfra/fp8','input_cap':.02,'output_cap':.04,'release':'2024-07-23'},
 {'id':'google/gemma-3-12b-it','slug':'gemma3','provider':'deepinfra/bf16/flex','input_cap':.05,'output_cap':.15,'release':'2025-03-12'},
 {'id':'nvidia/nemotron-3-nano-30b-a3b','slug':'nemotron3','provider':'nebius/fp8','input_cap':.06,'output_cap':.24,'release':'2025-12-15','reasoning':{'enabled':False}},
 {'id':'openai/gpt-4.1-mini-2025-04-14','slug':'gpt41mini','provider':'openai','input_cap':.40,'output_cap':1.60,'release':'2025-04-14','allowed_actual_alias':'openai/gpt-4.1-mini'},
]


def upper_bound(messages,config,max_output=MAX_OUTPUT):
    # UTF-8 bytes conservatively bound ordinary text token counts; add ample
    # chat framing overhead. Use price ceilings, not a cheaper observed quote.
    input_bound=sum(len(m['content'].encode('utf-8')) for m in messages)+512
    return (input_bound*config['input_cap']+max_output*config['output_cap'])/1e6


def reserve(ledger,amount):
    committed=sum(r.get('charged_or_reserved_usd',0) for r in ledger)
    if not math.isfinite(amount) or amount<0 or committed+amount>CAP_USD+1e-12:raise RuntimeError('Local spending cap would be exceeded')
    row={'attempt_started_at':pilot.now(),'reserved_usd':amount,'charged_or_reserved_usd':amount,'settled':False}
    ledger.append(row)
    return row


def call(folder,name,config,payload,*,max_attempts=2):
    folder.mkdir(parents=True,exist_ok=True)
    path=folder/(name+'.json')
    messages=[{'role':'system','content':SYSTEM},{'role':'user','content':json.dumps(payload,ensure_ascii=False)}]
    body={'model':config['id'],'messages':messages,'temperature':0,'max_tokens':MAX_OUTPUT,'provider':{'only':[config['provider']],'allow_fallbacks':False,'max_price':{'prompt':config['input_cap'],'completion':config['output_cap']}}}
    if config.get('reasoning') is not None:body['reasoning']=config['reasoning']
    fingerprint=hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest()
    if path.exists():
        record=pilot.read(path)
        if record['request_sha256']!=fingerprint:raise RuntimeError('Changed request; new run directory required')
        if record.get('status')=='ok':return record['output']
        raise RuntimeError('Failed request already recorded; no silent reset of retry budget')
    record={'request':body,'request_sha256':fingerprint,'requested_model':config['id'],'started_at':pilot.now(),'attempts':[]}
    ledger_path=OUT/'spending_ledger.json'
    for attempt in range(max_attempts):
        ledger=pilot.read(ledger_path) if ledger_path.exists() else []
        entry=reserve(ledger,upper_bound(messages,config));entry.update(model=config['id'],checkpoint=folder.name,stage=name,attempt=attempt+1)
        pilot.write(ledger_path,ledger)
        req=urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENROUTER_API_KEY'],'Content-Type':'application/json'})
        fatal=False
        fatal_message=None
        try:
            with urllib.request.urlopen(req,timeout=100) as response:obj=json.load(response)
            usage=obj.get('usage',{});cost=usage.get('cost')
            if type(cost) in (int,float) and math.isfinite(cost) and cost>=0:
                entry.update(charged_or_reserved_usd=cost,reported_cost_usd=cost,settled=True)
            entry.update(response_id=obj.get('id'),actual_model=obj.get('model'),usage=usage)
            allowed={config['id']}
            if config.get('allowed_actual_alias'):allowed.add(config['allowed_actual_alias'])
            if obj.get('model') not in allowed:raise RuntimeError('Unexpected served model; stopped')
            if type(cost) in (int,float) and cost>entry['reserved_usd']+1e-8:raise RuntimeError('Reported charge exceeded conservative bound; stopped')
            content=obj['choices'][0]['message'].get('content')
            # Keep each completed attempt, including invalid/truncated answers.
            record['attempts'].append({'at':pilot.now(),'response_id':obj.get('id'),'actual_model':obj.get('model'),'usage':usage,'finish_reason':obj['choices'][0].get('finish_reason'),'response_content':content})
            output=pilot.parse_object(content)
            if not isinstance(output,dict) or not pilot.valid_probability(output.get('probability')):raise ValueError('Invalid fractional probability')
            record.update(status='ok',output=output,completed_at=pilot.now())
            pilot.write(ledger_path,ledger);pilot.write(path,record)
            print(config['slug'],folder.name,name,output['probability'],flush=True)
            return output
        except urllib.error.HTTPError as exc:
            # Retain the reservation conservatively when no charge is returned.
            try:er=json.loads(exc.read(8000)).get('error',{});message=er.get('message')
            except Exception:message=None
            if isinstance(message,str):message=re.sub(r'sk-or-v1-[0-9a-f]+','[REDACTED]',message)
            record['attempts'].append({'at':pilot.now(),'http_status':exc.code,'message':message})
            entry.update(http_status=exc.code)
            fatal=exc.code not in (429,500,502,503,504)
        except RuntimeError as exc:
            record['attempts'].append({'at':pilot.now(),'fatal_error':str(exc)});fatal=True;fatal_message=str(exc)
        except (ValueError,KeyError,IndexError,TypeError,TimeoutError,urllib.error.URLError) as exc:
            record['attempts'].append({'at':pilot.now(),'error_type':type(exc).__name__})
        pilot.write(ledger_path,ledger);pilot.write(path,record)
        if fatal:
            if fatal_message:
                record.update(status='error',completed_at=pilot.now());pilot.write(path,record)
                raise RuntimeError(fatal_message)
            break
        if attempt+1<max_attempts:time.sleep(3)
    record.update(status='error',completed_at=pilot.now());pilot.write(path,record)
    raise RuntimeError('Request failed: '+config['slug']+'/'+folder.name+'/'+name)


def run():
    OUT.mkdir(parents=True,exist_ok=True)
    packets=prepare()
    # The prior flag was specific to the free Omni model. Every paid candidate
    # here was released before all six cutoffs, so do not copy that flag.
    for p in packets:p.pop('model_release_precedes_cutoff',None)
    pilot.write(OUT/'packets.json',packets)
    metadata=[]
    for c in MODELS:
        obj=pilot.get('https://openrouter.ai/api/v1/models/'+c['id']+'/endpoints')
        eligible=[e for e in obj['data'].get('endpoints',[]) if e.get('tag')==c['provider'] and e.get('status')==0 and float(e['pricing']['prompt'])*1e6<=c['input_cap']+1e-9 and float(e['pricing']['completion'])*1e6<=c['output_cap']+1e-9]
        if not eligible:raise RuntimeError('Pinned provider unavailable within cap: '+c['id'])
        metadata.append({'config':c,'endpoint':eligible[0],'checked_at':pilot.now(),'hosted_weights_attested':False})
    pilot.write(OUT/'model_metadata.json',metadata)
    results=[]
    for c in MODELS:
        for p in packets:
            folder=OUT/c['slug']/p['snapshot_id']
            evidence={'analyst_reasoning_without_odds':p['initial_analyst_reasoning'],'archived_context':p['context_sources'],'factual_excerpts':p['reviewed_factual_excerpts']}
            base={k:p[k] for k in ['information_cutoff_utc','question','resolution_criteria']}
            own=None;proposal=None;errors=[]
            try:
                own=call(folder,'before_consensus',c,{**base,'task':'Forecast the exact event from this historical evidence. Numerical forecasts are withheld. Return exactly JSON keys: probability (number from zero to one), evidence_ids (list), reason (brief text).','evidence':evidence})
                known={s['source_id'] for s in p['human_registry']+p['context_sources']}
                validate_flat(own,known)
                proposal=call(folder,'after_consensus',c,{**base,'task':'Compare M1 with C1. Keep C1 if disagreement is below ten percentage points. Otherwise re-examine evidence for and against C1. Final must be within five percentage points of C1. Repeated facts are not new discoveries. Return exactly JSON keys: probability (fraction), evidence_ids (list), update_type (new_evidence/reweighted_existing_evidence/consensus_only/no_update), reason (brief source-cited explanation of the shift from M1), counterargument (brief text). Numbers are allowed in these explanations.','own_estimate':{'source_id':'M1','probability':own['probability'],'reason':own['reason']},'crowd':{'source_id':'C1',**p['crowd']},'human_registry':p['human_registry'],'all_prior_evidence':evidence,'archive_scope':'Only previously supplied reviewed archival material. No new external document has been retrieved.'})
                try:validate_flat(proposal,known|{'C1'},p['crowd']['probability'],own['probability'])
                except ValueError as exc:errors.append(str(exc))
                status='completed_pending_review'
            except RuntimeError as exc:
                if 'spending cap' in str(exc) or 'Unexpected served' in str(exc) or 'exceeded conservative' in str(exc):raise
                status='blocked';errors.append(str(exc))
            except (ValueError,KeyError,TypeError) as exc:status='blocked';errors.append(str(exc))
            results.append({'model_id':c['id'],'model_slug':c['slug'],'snapshot_id':p['snapshot_id'],'information_cutoff_utc':p['information_cutoff_utc'],'status':status,'initial_output':own,'proposed_output':proposal,'crowd_probability':p['crowd']['probability'],'validation_errors':errors,'model_release_precedes_cutoff':c['release']<p['information_cutoff_utc'][:10]})
            pilot.write(OUT/'forecast_results.json',results)
    print('Finished paid records:',len(results),flush=True)

if __name__=='__main__':run()
