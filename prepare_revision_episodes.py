"""Freeze source-only, event-balanced revision episodes before model generation.
No outcome labels or post-outcome timing evidence are loaded by this script.
"""
import collections
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'training_data';V2=DATA/'v2'
def rows(path):return [json.loads(s) for s in path.read_text().splitlines() if s.strip()]
def digest(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()
def family(p):
    if p['event_family'] in ['anthropic-ipo','openai-ipo']:return 'ai-company-ipo-2026'
    if p['event_key']=='metaculus:44913':return 'toronto-election-2026'
    return p['event_family']
def origin(source):
    if 'crsreport' in source['url'] or 'everycrsreport.com' in source['url']:return 'congressional-research-service'
    return source['independence_group']
def main():
    screened=rows(V2/'screened_checkpoints.jsonl');chosen={};skipped=[]
    # Forward chronological selection, not the last point before the realized outcome.
    for p in sorted(screened,key=lambda r:(r['information_cutoff_utc'],r['event_key'])):
        if p['event_key'] in chosen:continue
        if p['provisional_split'] in ['validation_locked','test_locked']:continue
        c=p['human_consensus']['crowd_proxy']
        enough=(len({origin(s) for s in p['factual_sources']})>=2 or (bool(p['factual_sources']) and bool(p['analyst_sources'])))
        if not enough or not c or c['age_days']>30:continue
        episode={'episode_id':p['checkpoint_id'],'event_key':p['event_key'],'event_family':family(p),'partition':'development_exposed' if p['provisional_split']=='development_exposed' else 'train_candidate','information_cutoff_utc':p['information_cutoff_utc'],'question':p['question'],'resolution_criteria':p['resolution_criteria'],'factual_sources':p['factual_sources'],'analyst_sources':p['analyst_sources'],'public_sources':p.get('public_sources',[]),'consensus':p['human_consensus'],'timing_screen':'passed_conservative_screen','training_ready':False,'remaining_gates':['Independent outcome/target adjudication and first-public-signal review','Evidence and rationale semantic review','Current consensus/proxy representativeness review'],'selection_rule':'Earliest source-eligible checkpoint in forward time; one episode per event; no selection by forecast performance or outcome.'}
        episode['packet_sha256']=digest(episode);chosen[p['event_key']]=episode
    selected=list(chosen.values());(V2/'revision_episode_packets.jsonl').write_text(''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in selected))
    cohort=rows(DATA/'cohort.jsonl');inventory=rows(DATA/'event_inventory.jsonl');cohort_keys={r['event_key'] for r in cohort}
    assignments=[]
    # Preserve existing held-outs; this is not an invitation to generate training labels there.
    for e in cohort:
        assignments.append({'event_key':e['event_key'],'event_family':family(e),'partition':e['provisional_split'],'training_generation_allowed':e['provisional_split'] not in ['validation_locked','test_locked'],'family_review_required':True})
    # Commit a deterministic reserve before collecting sources/generating outputs.
    # Unknown family structure blocks promotion: hashes alone do not prove independence.
    reserve=[]
    family_partitions={}
    for item in assignments:
        previous=family_partitions.setdefault(item['event_family'],item['partition'])
        if previous!=item['partition']:raise RuntimeError('Current cohort family split conflict')
    carry={'train_candidate':'future_training_candidate','validation_locked':'future_validation_reserve','test_locked':'future_test_reserve','development_exposed':'future_development_exposed'}
    for e in inventory:
        if e['event_key'] in cohort_keys:continue
        f=family(e);bucket=int(hashlib.sha256(('consensus-v2-reserve:'+f).encode()).hexdigest()[:8],16)%10
        assigned=carry[family_partitions[f]] if f in family_partitions else 'future_test_reserve' if bucket<2 else 'future_validation_reserve' if bucket==2 else 'future_training_candidate'
        reserve.append({'event_key':e['event_key'],'event_family':f,'partition':assigned,'family_review_required':True,'source_research_status':'not_admitted','generation_allowed':False})
    (V2/'partition_manifest.json').write_text(json.dumps({'current_cohort':assignments,'reserve':reserve,'reserve_rule':'Family-hashed assignment fixed before new source collection or generation; requires manual family review before use.','exact_final_test_performance_claim':False,'test_reserve_is_not_yet_a_validated_evaluation_set':True},indent=2)+'\n')
    summary={'episodes_selected':len(selected),'distinct_events':len(chosen),'distinct_event_families':len({p['event_family'] for p in selected}),'prior_generated_distinct_events':2,'partition_counts':dict(collections.Counter(p['partition'] for p in selected)),'existing_locked_cohort_events_not_generated':sum(e['provisional_split'] in ['validation_locked','test_locked'] for e in cohort),'additional_inventory_events_reserved':len(reserve),'reserve_partition_counts':dict(collections.Counter(e['partition'] for e in reserve)),'outcome_labels_read':False,'training_ready':0}
    (V2/'episode_selection_summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
