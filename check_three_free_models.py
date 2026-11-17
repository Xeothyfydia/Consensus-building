"""Record three free small-active candidates and bounded endpoint checks."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.request
import urllib.error
import time

ROOT=Path(__file__).resolve().parent
CANDIDATES=[
 {'model_id':'cohere/north-mini-code:free','hf_repo':'CohereLabs/North-Mini-Code-1.0','release_date':'2026-06-09','active_parameters_billion':3,'training_cutoff':'Not explicitly stated in the inspected developer card','release_source':'https://huggingface.co/blog/CohereLabs/introducing-north-mini-code'},
 {'model_id':'nvidia/nemotron-3.5-lightning:free','hf_repo':'nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16','release_date':'2026-08-11','active_parameters_billion':3,'training_cutoff':'Pretraining September 2025; post-training May 2026; developer model dates December 2025–May 2026','release_source':'https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16'},
 {'model_id':'recursive/flint-v1.0:free','hf_repo':'RecursiveSI/flint','release_date':'2026-10-21','active_parameters_billion':2.5,'training_cutoff':'Developer-stated knowledge cutoff June 2026; exact all-stage completion date not separately stated','release_source':'https://huggingface.co/RecursiveSI/flint/commit/2a247be0c0aec895ccb0ac7ca92229ec6df37288'},
]

def get(url):
    with urllib.request.urlopen(url,timeout=30) as response:return response.read()

def main():
    catalog=json.loads(get('https://openrouter.ai/api/v1/models'))['data'];rows=[]
    for c in CANDIDATES:
        row={**c,'checked_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'proposed_simulated_forecast_utc':'2026-10-25T00:15:00+00:00','historical_hosted_checkpoint_attested':False}
        model=next((m for m in catalog if m['id']==c['model_id']),None)
        if not model or any(float(model['pricing'][k])!=0 for k in ['prompt','completion']):raise RuntimeError('Required free route unavailable')
        row['catalog_metadata']=model
        meta=json.loads(get('https://huggingface.co/api/models/'+c['hf_repo']))
        url='https://huggingface.co/'+c['hf_repo']+'/raw/'+meta['sha']+'/README.md';card=get(url)
        row.update(developer_card_url=url,developer_card_sha256=hashlib.sha256(card).hexdigest(),hf_repo_created_at=meta.get('createdAt'),hf_revision=meta['sha'])
        text=card.decode(errors='replace');excerpts=[]
        for term in ['cutoff','cut-off','Model Dates','Release Date']:
            for match in list(re.finditer(re.escape(term),text,re.I))[:2]:excerpts.append(text[max(0,match.start()-60):match.end()+180])
        row['date_excerpts']=excerpts
        body={'model':c['model_id'],'messages':[{'role':'user','content':'Reply OK.'}],'max_tokens':96,'reasoning':{'effort':'low','exclude':True},'provider':{'max_price':{'prompt':0,'completion':0},'allow_fallbacks':False}}
        request=urllib.request.Request('https://openrouter.ai/api/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENROUTER_API_KEY'],'Content-Type':'application/json'})
        try:
            with urllib.request.urlopen(request,timeout=60) as response:
                obj=json.load(response);row['health_check']={'status':response.status,'usage':obj.get('usage'),'actual_model':obj.get('model'),'content':obj['choices'][0]['message'].get('content'),'finish_reason':obj['choices'][0].get('finish_reason')}
        except urllib.error.HTTPError as exc:
            try:er=json.loads(exc.read(16000)).get('error',{});m=er.get('metadata',{})
            except Exception:er={};m={}
            row['health_check']={'status':exc.code,'message':er.get('message'),'limit_source':m.get('limit_source'),'provider_name':m.get('provider_name')}
        except Exception as exc:row['health_check']={'error_type':type(exc).__name__}
        rows.append(row)
        (ROOT/'data/acquisition/three_free_candidates.json').write_text(json.dumps(rows,indent=2)+'\n')
        print(c['model_id'],row['health_check'],flush=True)
        time.sleep(1)

if __name__=='__main__':main()
