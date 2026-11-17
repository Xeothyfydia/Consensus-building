"""Post-hoc prompt-quality diagnostic; not a fresh accuracy benchmark."""
import json
from pathlib import Path
import pilot
from retrospective_diagnostic import packet,MODEL
from guarded_consensus import registry_check,need_research,retrieve,validate_adjustment
from short_forecast_prompt import SYSTEM

OUT=pilot.ROOT/'runs/nrsc-short-v3-2026-11-17'

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    selected=[m for m in pilot.get('https://openrouter.ai/api/v1/models')['data'] if m['id']==MODEL]
    if len(selected)!=1 or not MODEL.endswith(':free') or any(float(selected[0]['pricing'][k])!=0 for k in ['prompt','completion']):raise RuntimeError('Required free model unavailable')
    pilot.write(OUT/'model_metadata.json',{'checked_at':pilot.now(),'model':selected[0]})
    pilot.SYSTEM=SYSTEM
    p=packet();ctx=p['context'];anchor=p['baseline']['probability']
    humans=[]
    for n,s in enumerate(p['analysts'],1):
        humans.append({'source_id':'H'+str(n),'origin':'human_analyst','author':s['author'],'reported_probability':s['probability'],'reported_event':('NRSC prevailing' if s['probability'] is not None else 'Upholding coordinated expenditure limits is unlikely'),'numerically_comparable_to_target':False,'source':s})
    registry_check(humans)
    pilot.write(OUT/'immutable_source_registry.json',{'human_registry':humans,'crowd_anchor':{'source_id':'C1','origin':'archived_crowd_not_expert_consensus',**p['baseline']},'registry_is_host_owned':True})
    independent=pilot.call(OUT,'independent',MODEL,{**ctx,'task':'Forecast independently. JSON: {"probability": number from 0 to 1, "reason": brief text}. No numbers in reason.'},'forecast')
    pilot.write(OUT/'own_estimate.json',{'source_id':'M1','origin':'model_forecast','probability':independent['probability']})
    # AI 1 never sees M1. All human numbers are host-injected, not model-generated.
    synthesis=pilot.call(OUT,'analyst_synthesis',MODEL,{**ctx,'task':'Summarize human views only. JSON: {"source_ids": [H IDs in input order], "direction": "leans_toward_weaker_limits" or "mixed" or "insufficient", "cautions": brief text without numbers}. Do not invent consensus odds.','human_sources':humans},'guarded_synthesis')
    if set(synthesis)!={'source_ids','direction','cautions'} or synthesis['source_ids']!=[h['source_id'] for h in humans] or synthesis['direction'] not in ['leans_toward_weaker_limits','mixed','insufficient']:raise ValueError('Invalid analyst synthesis schema')
    import re
    if not isinstance(synthesis['cautions'],str):raise ValueError('Cautions must be text')
    caution_text=synthesis['cautions']
    for human in humans:
        caution_text=re.sub(r'\b'+re.escape(human['source_id'])+r'\b','SOURCE',caution_text)
    if re.search(r'\d|percent',caution_text,re.I):raise ValueError('Numerical human claims forbidden in narrative')
    trigger=need_research(independent['probability'],anchor)
    # Query only pre-reviewed archived summaries, never current pages or search snippets.
    pool=[]
    for n,s in enumerate(p['followup'],1):
        pool.append({'source_id':'A'+str(n),'reviewed':True,'capture_timestamp':s['capture_timestamp'],'archive_url':s['archive_url'],'payload_sha256':s['payload_sha256'],'text':' '.join(s['published_reasoning']),'role':s['role']})
    previous=pilot.read(pilot.ROOT/'data/historical_reconstruction/reviews.json')
    for s in previous:
        if s['event_id']=='42088':pool.append({'source_id':'A'+str(len(pool)+1),'reviewed':True,'capture_timestamp':s['capture_timestamp'],'archive_url':s['archive_url'],'payload_sha256':s['payload_sha256'],'text':s['summary'],'role':s['evidence_role']})
    plan=None;retrieved=[]
    if trigger:
        plan=pilot.call(OUT,'archival_queries',MODEL,{**ctx,'task':'Give one or two archive queries for missing facts, for and against the forecast. Ask only about facts available by the evidence cutoff. JSON: {"queries": [strings]}.','own_estimate':{'source_id':'M1','probability':independent['probability']},'anchor':{'source_id':'C1','probability':anchor,'timestamp':p['baseline']['timestamp']},'human_synthesis':synthesis,'archive_index':[{'source_id':s['source_id'],'role':s['role']} for s in pool]},'plan')
        retrieved=retrieve(plan['queries'],pool,'20260510000000')
    pilot.write(OUT/'retrieval.json',{'triggered':trigger,'threshold_absolute_probability':.10,'queries':plan,'pool':pool,'retrieved':retrieved,'scope':'keyword-ranked reviewed archival summaries; not exhaustive web search','missing_query_coverage_possible':True})
    if trigger and retrieved:
        proposal=pilot.call(OUT,'bounded_adjustment',MODEL,{**ctx,'task':'Adjust C1 only for useful new archive evidence. Zero is valid. JSON: {"adjustment": delta from -0.05 to 0.05, "evidence_ids": [retrieved A IDs], "new_information": boolean, "counterargument": brief text, "reason": brief text}. No estimates in text; source IDs are allowed.','own_estimate':{'source_id':'M1','origin':'model_forecast','probability':independent['probability']},'anchor':{'source_id':'C1','origin':'frozen_crowd','probability':anchor,'timestamp':p['baseline']['timestamp']},'host_owned_human_registry':humans,'human_synthesis':synthesis,'retrieved_archival_evidence':retrieved},'guarded_adjustment')
    else:
        proposal={'adjustment':0,'evidence_ids':[],'new_information':False,'counterargument':'No validated new archival evidence warrants a change.','reason':'Keep the anchor because disagreement is small or retrieval yielded no eligible source.'}
    try:validated=validate_adjustment(proposal,anchor,{r['source_id'] for r in retrieved},trigger)
    except ValueError as exc:
        pilot.write(OUT/'result.json',{'status':'blocked_validation_failure','error':str(exc),'proposal':proposal});raise
    pilot.write(OUT/'result.json',{'status':'completed_pending_semantic_review','model':MODEL,'own_estimate_id':'M1','own_estimate':independent['probability'],'anchor_id':'C1','anchor':anchor,'research_triggered':trigger,'validated_adjustment':validated,'analyst_probabilities':[{k:h[k] for k in ['source_id','origin','reported_probability','reported_event','numerically_comparable_to_target']} for h in humans],'post_hoc_quality_experiment':True,'accuracy_claim_supported':False})
    print(json.dumps(pilot.read(OUT/'result.json'),indent=2))

if __name__=='__main__':run()
