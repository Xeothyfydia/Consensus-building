"""Read-only measurement of the staged training corpus; no inference/network calls.
Writes a separate audit JSON. Outcome labels are read only for dataset review.
"""
import collections
import hashlib
import json
from pathlib import Path
from prepare_training_checkpoints import eligible,parse
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'training_data'
def read_rows(name):return [json.loads(s) for s in (DATA/name).read_text().splitlines() if s.strip()]
def main():
    packets=read_rows('checkpoints.jsonl');sources=read_rows('reviewed_sources.jsonl');teachers=read_rows('provisional_teacher_records.jsonl');cohort=read_rows('cohort.jsonl');labels={r['event_key']:r for r in read_rows('outcome_labels_DO_NOT_PROMPT.jsonl')}
    states=collections.defaultdict(set);states_with_crowd=set();observations=set();temporal_errors=[];same_fact_groups=[]
    for r in packets:
        all_sources=r['factual_sources']+r['analyst_sources']+r.get('public_sources',[])
        state=tuple(sorted(s['source_id'] for s in all_sources));states[r['event_key']].add(state)
        c=r['human_consensus']['crowd_proxy']
        states_with_crowd.add((r['event_key'],state,c['probability'] if c else None,c['observed_at_utc'] if c else None))
        if c:observations.add((r['event_key'],c['observed_at_utc'],c['probability']))
        if not parse(r['definition_commit_timestamp'])<parse(r['information_cutoff_utc']):temporal_errors.append({'checkpoint':r['checkpoint_id'],'error':'definition_after_cutoff'})
        for s in all_sources:
            if not eligible(s,r['information_cutoff_utc']):temporal_errors.append({'checkpoint':r['checkpoint_id'],'source_id':s['source_id'],'error':'source_after_cutoff'})
        if len({s['independence_group'] for s in r['factual_sources']})<len(r['factual_sources']):same_fact_groups.append(r['checkpoint_id'])
    packet_by_id={r['checkpoint_id']:r for r in packets};teacher_input_stats={}
    for kind,field,key in [('initial','initial_estimate','factual_sources'),('human','published_analyst_summary','analyst_sources')]:
        by_event=collections.defaultdict(set);mismatches=[]
        for r in teachers:
            call=json.loads((DATA/'teacher_calls'/(r[field]['call_prefix']+'-r0.json')).read_text());u=json.loads(call['request']['messages'][1]['content'])
            digest=hashlib.sha256(json.dumps(u['sources'],sort_keys=True).encode()).hexdigest();by_event[r['event_key']].add(digest)
            current=[{k:s[k] for k in ['source_id','summary','published_reasons','limitations']} for s in packet_by_id[r['checkpoint_id']][key]]
            if u['sources']!=current:mismatches.append(r['checkpoint_id'])
        teacher_input_stats[kind]={'distinct_source_contents_by_event':{k:len(v) for k,v in by_event.items()},'records_differing_from_current_source_contents':len(mismatches),'differing_checkpoint_ids':mismatches}
    stats={'scope':'Current training_data corpus, not earlier diagnostic forecasting runs.','inventory_events':len(read_rows('event_inventory.jsonl')),'cohort_events':len(cohort),'checkpoint_packets':len(packets),'reviewed_sources':len(sources),'training_ready':sum(r['training_ready'] for r in packets),'event_timing_pending':sum(r['event_time_audit']=='pending' for r in packets),'source_or_definition_cutoff_errors_detected':temporal_errors,'expert_consensus_null':sum(r['human_consensus']['expert_consensus_probability'] is None for r in packets),'crowd_proxy_missing':sum(r['human_consensus']['crowd_proxy'] is None for r in packets),'crowd_proxy_over_30_days_old':sum(bool(r['human_consensus']['crowd_proxy']) and r['human_consensus']['crowd_proxy']['age_days']>30 for r in packets),'oldest_crowd_age_days':max(r['human_consensus']['crowd_proxy']['age_days'] for r in packets if r['human_consensus']['crowd_proxy']),'unique_source_sets_within_events':sum(len(v) for v in states.values()),'unique_source_and_crowd_states':len(states_with_crowd),'distinct_crowd_observations':len(observations),'events_with_one_unchanged_source_set':sum(len(v)==1 for v in states.values()),'checkpoints_without_facts':sum(not r['factual_sources'] for r in packets),'checkpoints_with_fewer_than_two_facts':sum(len(r['factual_sources'])<2 for r in packets),'checkpoints_without_analysts':sum(not r['analyst_sources'] for r in packets),'checkpoints_with_fewer_than_two_analyst_groups':sum(r['coverage']['independent_analyst_groups']<2 for r in packets),'checkpoints_without_public_perspectives':sum(not r['human_consensus']['public_commentary_by_source'] for r in packets),'checkpoints_with_multiple_facts_from_same_group':len(same_fact_groups),'sources_without_publication_date':sum(not s.get('publication_date') for s in sources),'analyst_tier_counts':dict(collections.Counter(s['commentator_tier'] for s in sources if s['source_class']=='analyst')),'numerical_analyst_forecasts':[{'source_id':s['source_id'],'probability':s['reported_probability'],'target':s['reported_event'],'exact_event_match_verified':s['exact_event_match_verified']} for s in sources if s['source_class']=='analyst' and s['reported_probability'] is not None],'teacher_records':len(teachers),'teacher_events':len({r['event_key'] for r in teachers}),'teacher_records_by_split':dict(collections.Counter(r['provisional_split'] for r in teachers)),'cohort_events_by_split':dict(collections.Counter(r['provisional_split'] for r in cohort)),'teacher_inputs':teacher_input_stats,'teacher_probability_counts':dict(collections.Counter(str(r['initial_estimate']['output']['probability']) for r in teachers)),'cohort_outcome_counts':dict(collections.Counter(str(labels[r['event_key']]['resolved_to']) for r in cohort)),'teacher_outcome_counts':dict(collections.Counter(str(labels[r['event_key']]['resolved_to']) for r in teachers)),'post_consensus_revision_records_in_teacher_dataset':sum(any(k in r for k in ['adjusted_forecast','post_consensus_forecast','revised_estimate']) for r in teachers),'semantic_review_pending':sum(r.get('semantic_review')=='pending' for r in teachers),'generation_eligible_checkpoints':sum(r['teacher_generation_eligible'] for r in packets),'generation_eligible_events':len({r['event_key'] for r in packets if r['teacher_generation_eligible']})}
    (DATA/'training_gap_audit.json').write_text(json.dumps(stats,indent=2)+'\n');print(json.dumps(stats,indent=2))
if __name__=='__main__':main()
