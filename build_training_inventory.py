"""Publication-aware ForecastBench training staging; labels never enter packets."""
import concurrent.futures
import csv
import datetime as dt
import hashlib
import json
from pathlib import Path
import re
import urllib.parse
import urllib.request
import urllib.error

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'training_data'

def write(path,obj):path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def jsonl(path,rows):path.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
def family(source,id,title):
    t=title.lower()
    tags=[('usmca',['usmca']),('nrsc',['national republican senator']),('midterms2026',['senate in 2026','senate control','2026 toronto','olivia chow']),('anthropic-ipo',['anthropic','ipo']),('openai-ipo',['openai','ipo']),('powell',['powell']),('middle-east2026',['houthi','iran','israel','leban','palestin']),('uk-leadership2026',['starmer','labour party leadership']),('russia-ukraine2026',['putin','zelensky','russia']),('waymo2026',['waymo']),('census2026',['census'])]
    for tag,terms in tags:
        if tag in ['anthropic-ipo','openai-ipo']:
            if all(x in t for x in terms):return tag
        elif any(x in t for x in terms):return tag
    return source+':'+str(id)

def split(group):
    if group in ['nrsc','midterms2026']:return 'development_exposed'
    bucket=int(hashlib.sha256(('consensus-training-v1:'+group).encode()).hexdigest()[:8],16)%10
    return 'test_locked' if bucket==0 else 'validation_locked' if bucket==1 else 'train_candidate'

def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Consensus-building research'}),timeout=35) as f:b=f.read()
    return json.loads(b),{'url':url,'sha256':hashlib.sha256(b).hexdigest(),'retrieved_at_utc':dt.datetime.now(dt.timezone.utc).isoformat()}

def get_round(date,ids,known):
    cutoff=(dt.date.fromisoformat(date)+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00'
    row={'round':date,'information_cutoff_utc':cutoff}
    try:
        if date in known:
            old=known[date];sha=old.get('original_commit',old.get('commit_sha'));when=old.get('original_commit_timestamp',old.get('commit_timestamp'))
        else:
            path='datasets/question_sets/'+date+'-llm.json'
            q=urllib.parse.urlencode({'path':path,'until':cutoff,'per_page':1})
            commits,meta=fetch('https://api.github.com/repos/forecastingresearch/forecastbench-datasets/commits?'+q)
            row['commit_lookup']=meta
            if not commits:return dict(row,status='no_prior_commit')
            sha=commits[0]['sha'];when=commits[0]['commit']['committer']['date']
        if not sha or dt.datetime.fromisoformat(when.replace('Z','+00:00'))>=dt.datetime.fromisoformat(cutoff):return dict(row,status='publication_not_verified')
        url=f'https://raw.githubusercontent.com/forecastingresearch/forecastbench-datasets/{sha}/datasets/question_sets/{date}-llm.json'
        obj,meta=fetch(url)
        selected=[q for q in obj['questions'] if (q['source'],str(q['id'])) in ids]
        # Whitelist question fields; current/late outcomes never enter this file.
        fields=['source','id','question','background','market_info_resolution_criteria','market_info_open_datetime','market_info_close_datetime','url','freeze_datetime','freeze_datetime_value','freeze_datetime_value_explanation']
        row.update(status='retrieved_original_file',commit_sha=sha,commit_timestamp=when,file_provenance=meta,questions=[{k:q.get(k) for k in fields} for q in selected])
    except urllib.error.HTTPError as e:row.update(status='retrieval_failed',http_status=e.code)
    except Exception as e:row.update(status='retrieval_failed',error=type(e).__name__)
    return row

def normalize(r):
    if not str(r.get('review_status','')).startswith('approved'):return None
    url=r['original_url'];role=r.get('role',r.get('evidence_role',r.get('evidence_kind')))
    reasons=r.get('published_reasoning',r.get('published_rationale',[]))
    reasons=[x.get('claim','') if isinstance(x,dict) else x for x in reasons]
    summary=r.get('summary',r.get('view_summary',r.get('prediction') if isinstance(r.get('prediction'),str) else ''))
    if not reasons and summary:reasons=[summary]
    prediction=r.get('prediction');reported=r.get('probability',r.get('explicit_event_probability'))
    event=r.get('prediction') if isinstance(r.get('prediction'),str) else None
    if isinstance(prediction,dict):reported=prediction.get('probability');event=prediction.get('predicted_event')
    group=r.get('independence_group') or urllib.parse.urlsplit(url).hostname or url
    if any(x in url for x in ['csis.org','ielp.worldtradelaw.net']):group='csis-and-citing-commentary'
    is_public=role in ['public_commentary','community_forecast_rationale']
    is_analyst=role in ['qualitative_analyst_context','qualitative_analyst_forecast','quantified_analyst_forecast','quantitative_model_forecast','conditional_scenario_context_not_direct_event_forecast']
    return {'source_id':'S'+hashlib.sha256((url+'@'+r['capture_timestamp']+'@'+r['payload_sha256']).encode()).hexdigest()[:12],'event_id':str(r['event_id']),'url':url,'archive_url':r['archive_url'],'capture_timestamp':r['capture_timestamp'],'payload_sha256':r['payload_sha256'],'publication_date':r.get('publication_date',prediction.get('release_date') if isinstance(prediction,dict) else None),'review_status':'reviewed_archived_paraphrase','role':role,'source_class':'public_commentary' if is_public else 'analyst' if is_analyst else 'factual_context','independence_group':group,'reported_probability':reported,'reported_event':event,'exact_event_match_verified':bool(r.get('exact_event_match_verified',False)),'published_reasons':reasons,'summary':summary,'counterarguments':r.get('counterarguments',r.get('explicit_counterarguments',[])),'limitations':r.get('limitations',r.get('reasoning_gaps_and_limits',r.get('dependency'))),'poll_vote_shares_percent':r.get('poll_vote_shares_percent'),'author':r.get('author'),'commentator_tier':r.get('commentator_tier','unclassified_analyst' if is_analyst else None),'expertise_evidence':r.get('expertise_evidence'),'public_commentary':r.get('public_commentary',[]),'support_locator':r.get('support_locator'),'reviewed_on':r.get('reviewed_on'),'authored_explanation_not_private_thoughts':True}

def main():
    DATA.mkdir(exist_ok=True)
    master_path=ROOT/'work/resolved-candidates.json'
    if master_path.exists():
        master=json.loads(master_path.read_text())
    else:
        # A fresh checkout can rebuild packets from the committed, pinned
        # inventory and label exports without the ignored discovery cache.
        saved=[json.loads(line) for line in (DATA/'event_inventory.jsonl').read_text().splitlines()]
        labels_by_key={r['event_key']:r for r in map(json.loads,(DATA/'outcome_labels_DO_NOT_PROMPT.jsonl').read_text().splitlines())}
        master={'upstream_commit':next(iter(labels_by_key.values()))['upstream_commit'],
                'rounds':[r['round'] for r in json.loads((DATA/'original_rounds.json').read_text())],
                'questions':[{'question':{k:r[k] for k in ['source','id','question','url']},
                              'resolution':{k:v for k,v in labels_by_key[r['event_key']].items() if k not in ['event_key','upstream_commit','date_is_provider_record_not_verified_event_publication']}} for r in saved]}
    inventory=[];labels=[]
    for r in master['questions']:
        q=r['question'];key=q['source']+':'+str(q['id']);group=family(q['source'],q['id'],q['question'])
        inventory.append({'event_key':key,'source':q['source'],'id':str(q['id']),'question':q['question'],'url':q.get('url'),'event_family':group,'provisional_split':split(group),'family_review_required':True,'selection':'full resolved-question inventory; not all yet timing-audited'})
        labels.append({'event_key':key,**r['resolution'],'upstream_commit':master['upstream_commit'],'date_is_provider_record_not_verified_event_publication':True})
    jsonl(DATA/'event_inventory.jsonl',inventory);jsonl(DATA/'outcome_labels_DO_NOT_PROMPT.jsonl',labels)
    cohort=json.loads((ROOT/'data/retrospective-candidates/current_events_shortlist.json').read_text())['questions'];ids={(r['question']['source'],str(r['question']['id'])) for r in cohort}
    jsonl(DATA/'cohort.jsonl',[r for r in inventory if (r['source'],r['id']) in ids])
    known={r['round']:r for r in json.loads((ROOT/'data/consensus_snapshots/original_round_records.json').read_text()) if r.get('original_commit')}
    known.update({r['round']:r for r in json.loads((ROOT/'data/acquisition/original_question_versions.json').read_text()) if r.get('commit_sha')})
    path=DATA/'original_rounds.json';rounds=json.loads(path.read_text()) if path.exists() else []
    done={r['round'] for r in rounds if r.get('status')=='retrieved_original_file'}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for r in pool.map(lambda date:get_round(date,ids,known),[d for d in master['rounds'] if d not in done]):
            rounds=[x for x in rounds if x['round']!=r['round']]+[r];rounds.sort(key=lambda r:r['round']);write(path,rounds)
            print(r['round'],r['status'],len(r.get('questions',[])),flush=True)
    sources=[]
    for file in ['data/historical_reconstruction/reviews.json','data/acquisition/targeted_reviews.json','data/social_reconstruction/reviews.json','training_data/new_reviews.json','training_data/perspective_reviews.json']:
        p=ROOT/file
        if p.exists():sources.extend(x for r in json.loads(p.read_text()) if (x:=normalize(r)))
    unique={(r['event_id'],r['url'],r['capture_timestamp'],r['payload_sha256']):r for r in sources};jsonl(DATA/'reviewed_sources.jsonl',list(unique.values()))
    print('Inventory',len(inventory),'cohort',len(ids),'sources',len(unique),flush=True)

if __name__=='__main__':main()
