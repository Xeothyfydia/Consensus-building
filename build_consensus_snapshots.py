"""Original-file, publication-aware NRSC snapshots. No model calls or labels."""
import concurrent.futures
import datetime as dt
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request
import urllib.error

ROOT=Path(__file__).resolve().parent
DEST=ROOT/'data/consensus_snapshots'
DATES=['2026-02-15','2026-03-01','2026-03-15','2026-03-29','2026-04-12','2026-04-26','2026-05-10','2026-05-24','2026-06-07','2026-06-21']

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Consensus-building-research'}),timeout=35) as f:b=f.read()
    return json.loads(b),{'url':url,'retrieved_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'sha256':hashlib.sha256(b).hexdigest()}

def before(value,cutoff):
    try:return dt.datetime.fromisoformat(value.replace('Z','+00:00'))<dt.datetime.fromisoformat(cutoff)
    except (ValueError,TypeError,AttributeError):return False

def eligible_source(source,cutoff):
    capture=source.get('capture_timestamp','')
    if len(capture)!=14 or not capture.isdigit():return False
    captured=dt.datetime.strptime(capture,'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
    if captured>=dt.datetime.fromisoformat(cutoff):return False
    published=source.get('publication_date')
    return not published or before(published+'T00:00:00+00:00',cutoff)

def collect(date):
    cutoff=(dt.date.fromisoformat(date)+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00'
    row={'round':date,'information_cutoff_utc':cutoff,'event_id':'42088'}
    try:
        path='datasets/question_sets/'+date+'-llm.json'
        query=urllib.parse.urlencode({'path':path,'until':cutoff,'per_page':1})
        commits,meta=get('https://api.github.com/repos/forecastingresearch/forecastbench-datasets/commits?'+query)
        row['commit_lookup']=meta
        if not commits:return dict(row,status='no_original_file_commit_found_before_cutoff')
        c=commits[0];when=c['commit']['committer']['date']
        row.update(original_commit=c['sha'],original_commit_timestamp=when)
        if not before(when,cutoff):return dict(row,status='excluded_nonprior_publication')
        obj,meta=get('https://raw.githubusercontent.com/forecastingresearch/forecastbench-datasets/'+c['sha']+'/'+path)
        row['original_file']=meta
        questions=[q for q in obj['questions'] if str(q['id'])=='42088' and q['source']=='metaculus']
        if len(questions)!=1:return dict(row,status='question_absent_from_this_round',matches=len(questions))
        q=questions[0];observed=q.get('freeze_datetime');value=float(q['freeze_datetime_value'])
        if not 0<=value<=1 or not before(observed,cutoff):return dict(row,status='excluded_invalid_or_nonprior_probability')
        row.update(status='original_round_probability_recovered',question=q['question'],resolution_criteria=q['market_info_resolution_criteria'],
          crowd_observation={'probability':value,'observed_at_utc':observed,'explanation':q.get('freeze_datetime_value_explanation'),'age_days_at_cutoff':(dt.datetime.fromisoformat(cutoff)-dt.datetime.fromisoformat(observed)).total_seconds()/86400,'provenance_class':'ForecastBench-reported_frozen_Metaculus_community_prediction','native_Metaculus_history_verified':False})
    except urllib.error.HTTPError as exc:row.update(status='retrieval_failed',http_status=exc.code)
    except Exception as exc:row.update(status='retrieval_failed',error_type=type(exc).__name__)
    return row

def main():
    DEST.mkdir(parents=True,exist_ok=True)
    path=DEST/'original_round_records.json'
    old=json.loads(path.read_text()) if path.exists() else []
    known={r['round'] for r in old}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        for row in pool.map(collect,[d for d in DATES if d not in known]):
            old.append(row);old.sort(key=lambda r:r['round']);path.write_text(json.dumps(old,indent=2)+'\n')
            print(row['round'],row['status'],row.get('crowd_observation',{}).get('probability'),flush=True)
    targeted=json.loads((ROOT/'data/acquisition/targeted_reviews.json').read_text())
    historic=json.loads((ROOT/'data/historical_reconstruction/reviews.json').read_text())
    sources=[r for r in targeted+historic if r['event_id']=='42088']
    snapshots=[]
    for row in old:
        cutoff=row['information_cutoff_utc']
        eligible=[s for s in sources if eligible_source(s,cutoff)]
        # Prefer the richer review where a source appears more than once.
        unique={s['original_url']:s for s in eligible}
        analysts=[s for s in unique.values() if s.get('role') in ['qualitative_analyst_forecast','quantified_analyst_forecast']]
        context=[s for s in unique.values() if s not in analysts]
        own_observation=row.get('crowd_observation')
        snapshots.append({'snapshot_id':row['round'],'information_cutoff_utc':cutoff,'definition_publication_verified_before_cutoff':'question' in row,
          'crowd_observation':own_observation,'missing_probability_reason':None if own_observation else row['status'],
          'analyst_sources':analysts,'context_sources':context,'last_known_analyst_opinions_not_fresh_consensus':True,
          'continuous_monitoring_complete':False,'model_forecast_run':False,'source_independence_and_resolution_timing_review_required':True})
    (DEST/'snapshots.json').write_text(json.dumps(snapshots,indent=2)+'\n')
    observations=[];seen=set()
    for row in old:
        obs=row.get('crowd_observation')
        if not obs:continue
        key=(obs['observed_at_utc'],obs['probability'])
        if key in seen:continue
        seen.add(key);observations.append({**obs,'round':row['round'],'file_commit':row['original_commit'],'file_commit_timestamp':row['original_commit_timestamp'],'source_url':row['original_file']['url'],'file_sha256':row['original_file']['sha256']})
    observations.sort(key=lambda r:r['observed_at_utc'])
    for n,row in enumerate(observations):row['change_percentage_points']=None if n==0 else round((row['probability']-observations[n-1]['probability'])*100,8)
    (DEST/'crowd_timeline.json').write_text(json.dumps(observations,indent=2)+'\n')
    lines=['# NRSC consensus snapshots','', 'Cutoffs are midnight UTC on the day after each ForecastBench round. Each question file must have a Git commit before its cutoff. Probability timestamps are the provider-recorded freeze times, typically eleven days before these cutoffs. No interpolation or forward-filling is used.','', '| Snapshot cutoff UTC | Crowd observation date | YES probability | Change from previous recovered point | Reviewed analyst sources available |','|---|---|---:|---:|---:|']
    changes={(r['observed_at_utc'],r['probability']):r['change_percentage_points'] for r in observations}
    for row in snapshots:
        obs=row['crowd_observation'];delta=changes[(obs['observed_at_utc'],obs['probability'])] if obs else None
        lines.append('| '+row['information_cutoff_utc'][:10]+' | '+(obs['observed_at_utc'][:10] if obs else 'Unavailable')+' | '+(f"{obs['probability']*100:.1f}%" if obs else 'Missing')+' | '+(f'{delta:+.1f} pp' if delta is not None else '—')+' | '+str(len(row['analyst_sources']))+' |')
    lines+=['','Crowd = reported Metaculus community estimate, not representative expert consensus. Earlier analyst views are retained only after a verified archive capture and remain labelled last-known; a lack of newer collected views does not prove the analyst held the same opinion.','', 'This is a sparse history, not a daily series. Missing rounds are explicitly missing. Git timestamps and provider metadata are provenance, not an independent trusted timestamp service or exhaustive native forecast history. The observations do not establish why probabilities changed.','', 'No model forecasts were rerun, no Brier scores were computed for these source-only snapshots, and no Metaculus API requests were made. No outcome labels enter the snapshot builder. Multiple snapshots of this case remain one dependent event for statistical evaluation.']
    (ROOT/'CONSENSUS_SNAPSHOTS.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':main()
