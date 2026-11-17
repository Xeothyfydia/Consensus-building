"""Temporal packets and coverage gates; outcomes remain outside model inputs."""
import datetime as dt
import json
from pathlib import Path
from build_training_inventory import DATA,ROOT,jsonl,write
from perspective_weighting import POLICY,opinion_weight


def read_jsonl(path):return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]
def parse(s):return dt.datetime.fromisoformat(s.replace('Z','+00:00'))

def eligible(s,cutoff):
    capture=s.get('capture_timestamp','')
    try:stamp=dt.datetime.strptime(capture,'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
    except (ValueError,TypeError):return False
    if stamp>=parse(cutoff):return False
    pub=s.get('publication_date')
    return not pub or parse(pub[:10]+'T00:00:00+00:00')<parse(cutoff)


def initial_fact(s):
    # Initial AI sees only factual-context sources, never analyst predictions.
    fields=['source_id','url','archive_url','capture_timestamp','payload_sha256','role','summary','published_reasons','limitations','poll_vote_shares_percent']
    return {k:s.get(k) for k in fields}


def main():
    cohort=read_jsonl(DATA/'cohort.jsonl');labels={r['event_key']:r for r in read_jsonl(DATA/'outcome_labels_DO_NOT_PROMPT.jsonl')}
    sources=read_jsonl(DATA/'reviewed_sources.jsonl');rounds=json.loads((DATA/'original_rounds.json').read_text())
    packets=[];coverage=[]
    for event in cohort:
        key=event['event_key'];versions=[]
        for r in rounds:
            if r.get('status')!='retrieved_original_file':continue
            for q in r['questions']:
                if (q['source'],str(q['id']))==(event['source'],event['id']):versions.append((r,q))
        if not versions:coverage.append({**event,'checkpoint_count':0,'blockers':['No original definition recovered']});continue
        versions.sort(key=lambda r:r[0]['commit_timestamp'])
        first=parse(versions[0][0]['information_cutoff_utc']);stop=parse(labels[key]['resolution_date'][:10]+'T00:00:00+00:00')
        dates={parse(r['information_cutoff_utc']) for r,q in versions}
        # Fixed cadence anchored to first publication, never counted backward
        # from resolution: daily for week one, weekly thereafter.
        dates|={first+dt.timedelta(days=n) for n in range(7)}
        cursor=first+dt.timedelta(days=13)
        while cursor<stop:dates.add(cursor);cursor+=dt.timedelta(days=7)
        dates=sorted(d for d in dates if first<=d<stop)
        event_rows=[]
        for time in dates:
            cutoff=time.isoformat();known=[(r,q) for r,q in versions if parse(r['commit_timestamp'])<time]
            if not known:continue
            definition,q=known[-1]
            available=[s for s in sources if s['event_id']==event['id'] and eligible(s,cutoff)]
            latest={}
            for s in sorted(available,key=lambda s:s['capture_timestamp']):latest[s['url']]=s
            available=list(latest.values())
            facts=[s for s in available if s['source_class']=='factual_context'];analysts=[s for s in available if s['source_class']=='analyst'];public=[s for s in available if s['source_class']=='public_commentary']
            observation=None
            try:
                probability=float(q['freeze_datetime_value']);observed=q['freeze_datetime']
                if 0<=probability<=1 and parse(observed)<time:observation={'probability':probability,'observed_at_utc':observed,'age_days':(time-parse(observed)).total_seconds()/86400,'type':'benchmark_reported_crowd_or_market_proxy','human_only_participation_verified':False,'source_url':definition['file_provenance']['url'],'file_sha256':definition['file_provenance']['sha256']}
            except (ValueError,TypeError,KeyError):pass
            groups={s['independence_group'] for s in analysts};blockers=[]
            if len(facts)<2:blockers.append('Fewer than two reviewed factual sources')
            if len(groups)<2:blockers.append('Fewer than two independent analyst groups with published reasons')
            if not observation:blockers.append('No verified pre-cutoff numerical crowd proxy')
            if observation and observation['age_days']>30:blockers.append('Crowd proxy more than thirty days old')
            if len(dates)<3:blockers.append('Fewer than three checkpoints for event')
            blockers+=['Actual event-publication timing audit pending','Semantic review of generated explanations pending']
            expert_values=[{'source_id':s['source_id'],'reported_probability':s['reported_probability'],'reported_event':s['reported_event'],'exact_event_match_verified':s['exact_event_match_verified']} for s in analysts if s['reported_probability'] is not None]
            checkpoint={'checkpoint_id':key+'@'+time.strftime('%Y%m%d'),'event_key':key,'event_family':event['event_family'],'provisional_split':event['provisional_split'],'information_cutoff_utc':cutoff,'question':q['question'],'resolution_criteria':q['market_info_resolution_criteria'],'definition_source_url':definition['file_provenance']['url'],'definition_commit':definition['commit_sha'],'definition_commit_timestamp':definition['commit_timestamp'],'factual_sources':facts,'analyst_sources':analysts,'public_sources':public,'human_consensus':{'crowd_proxy':observation,'expert_consensus_probability':None,'expert_probability_reason':'No independently reviewed exact-target aggregation is established; do not infer probabilities from qualitative views.','reported_analyst_estimates':expert_values,'archived_community_estimates':[{'source_id':s['source_id'],'reported_probability':s['reported_probability'],'reported_event':s['reported_event'],'human_only_participation_verified':False} for s in public if s['reported_probability'] is not None],'published_reasons_by_source':[{'source_id':s['source_id'],'reasons':s['published_reasons']} for s in analysts],'public_commentary_by_source':[{'source_id':s['source_id'],'comments':s.get('public_commentary',[]),'summary':s['summary'] if s['source_class']=='public_commentary' else None,'priority':1.0} for s in available if s.get('public_commentary') or s['source_class']=='public_commentary'],'analyst_perspective_priorities':[{'source_id':s['source_id'],'priority':opinion_weight(s),'commentator_tier':s['commentator_tier'],'independence_group':s['independence_group']} for s in analysts],'perspective_weighting_policy':POLICY,'market_reasoning_causality_verified':False},'coverage':{'factual_sources':len(facts),'analyst_sources':len(analysts),'independent_analyst_groups':len(groups),'blockers':blockers},'teacher_generation_eligible':len(facts)>=2 and bool(analysts) and observation is not None,'training_ready':False,'event_time_audit':'pending','explanation_annotation':'Published reasons and model-reported rationales only; no private internal thoughts.'}
            packets.append(checkpoint);event_rows.append(checkpoint)
        coverage.append({**event,'checkpoint_count':len(event_rows),'teacher_eligible_checkpoints':sum(p['teacher_generation_eligible'] for p in event_rows),'max_factual_sources':max((len(p['factual_sources']) for p in event_rows),default=0),'max_analyst_groups':max((p['coverage']['independent_analyst_groups'] for p in event_rows),default=0),'training_ready_checkpoints':0,'blockers':sorted({b for p in event_rows for b in p['coverage']['blockers']})})
    jsonl(DATA/'checkpoints.jsonl',packets);write(DATA/'coverage.json',coverage)
    write(DATA/'split_manifest.json',{'rule':'Stable hash of event-family, never checkpoint or outcome. All same-family events remain together.','assignments':[{k:r[k] for k in ['event_key','event_family','provisional_split']} for r in cohort],'family_review_required':True,'development_exposed_families':['nrsc','midterms2026'],'formal_heldout_claim':False})
    write(DATA/'manifest.json',{'schema_version':'1.0','created_at_utc':dt.datetime.now(dt.timezone.utc).isoformat(),'inventory_events':len(read_jsonl(DATA/'event_inventory.jsonl')),'cohort_events':len(cohort),'checkpoint_count':len(packets),'teacher_eligible_checkpoints':sum(p['teacher_generation_eligible'] for p in packets),'training_ready_checkpoints':0,'distinct_events_with_two_fact_sources':len({p['event_key'] for p in packets if len(p['factual_sources'])>=2}),'selection':'Coverage-first current-event seed cohort, not representative random benchmark sample.','model_call_budget':'Free routes only, max_price zero, no paid fallbacks.','source_coverage_exhaustive':False,'cutoff_rule':'Strictly before each checkpoint, and checkpoint strictly before dataset recorded resolution day; actual public event timing still requires audit.','labels_file':'outcome_labels_DO_NOT_PROMPT.jsonl','cadence':'Original round cutoffs plus daily first week and weekly thereafter from first recovered publication; no backwards scheduling from resolution.'})
    print(json.dumps(json.loads((DATA/'manifest.json').read_text()),indent=2))

if __name__=='__main__':main()
