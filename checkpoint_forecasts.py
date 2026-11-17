"""Six isolated cutoff forecasts, comparison, bounded review; labels scored later."""
import hashlib
import json
from pathlib import Path
import pilot
from retrospective_diagnostic import MODEL
from short_forecast_prompt import SYSTEM
from guarded_consensus import need_research,retrieve,validate_adjustment

ROOT=pilot.ROOT
OUT=ROOT/'runs/nrsc-checkpoints-2026-11-17'

def compact_source(s,source_id,show_probability=False):
    result={'source_id':source_id,'archive_url':s['archive_url'],'capture_timestamp':s['capture_timestamp'],'payload_sha256':s['payload_sha256'],'publication_date':s.get('publication_date'),'author':s.get('author'),'role':s.get('role',s.get('evidence_role')),'published_reasoning':s.get('published_reasoning',[]),'counterarguments':s.get('counterarguments',[]),'assumptions':s.get('explicit_assumptions',[]),'context':s.get('summary'),'limitations':s.get('limitations',s.get('dependency'))}
    if show_probability:result.update(reported_probability=s.get('probability'),reported_event=s.get('prediction'),exact_event_probability_equivalence_verified=False)
    return result

def prepare():
    rows=pilot.read(ROOT/'data/consensus_snapshots/snapshots.json')
    original={r['round']:r for r in pilot.read(ROOT/'data/consensus_snapshots/original_round_records.json')}
    packets=[]
    for r in rows:
        if not r.get('crowd_observation'):continue
        definition=original[r['snapshot_id']]
        cutoff=r['information_cutoff_utc']
        analysts=[compact_source(s,'H'+str(i+1),True) for i,s in enumerate(r['analyst_sources'])]
        # Preserve all reviewed reasoning/context. Withhold only explicit human
        # numerical predictions and the crowd probability from the first stage.
        initial_analysts=[{k:v for k,v in a.items() if k not in ['reported_probability','reported_event','exact_event_probability_equivalence_verified']} for a in analysts]
        contexts=[compact_source(s,'A'+str(i+1)) for i,s in enumerate(r['context_sources'])]
        # Reviewed factual excerpt from the archived Daily Signal article; present
        # at all six cutoffs via its January capture. Do not supply its odds yet.
        facts=[{'source_id':a['source_id'],'fact':'The administration is not defending coordinated expenditure limits; the Democratic National Committee intervened to defend them. The dispute concerns limits on party spending coordinated with candidates.'} for a in analysts if 'Spakovsky' in (a.get('author') or '')]
        p={'snapshot_id':r['snapshot_id'],'information_cutoff_utc':cutoff,'question':definition['question'],'resolution_criteria':definition['resolution_criteria'],'initial_analyst_reasoning':initial_analysts,'human_registry':analysts,'context_sources':contexts,'reviewed_factual_excerpts':facts,'crowd':r['crowd_observation'],'model_release_precedes_cutoff':cutoff>'2026-04-28T23:59:59+00:00','definition_original_commit':definition['original_commit'],'definition_original_file_url':definition['original_file']['url'],'last_known_analysts_not_fresh_consensus':True,'forecast_kind':'AI before numeric consensus; human reasoning is already visible'}
        for a in analysts+contexts:
            if a['capture_timestamp']>=cutoff[:10].replace('-','')+'000000':raise ValueError('Post-cutoff source')
        packets.append(p)
    return packets

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    models=[m for m in pilot.get('https://openrouter.ai/api/v1/models')['data'] if m['id']==MODEL]
    if len(models)!=1 or any(float(models[0]['pricing'][k])!=0 for k in ['prompt','completion']):raise RuntimeError('Required free model unavailable')
    pilot.write(OUT/'model_metadata.json',{'checked_at':pilot.now(),'model':models[0],'historical_weights_attested':False})
    pilot.SYSTEM=SYSTEM
    packets=prepare();pilot.write(OUT/'packets.json',packets)
    results=[]
    for p in packets:
        folder=OUT/p['snapshot_id'];folder.mkdir(exist_ok=True)
        base={k:p[k] for k in ['information_cutoff_utc','question','resolution_criteria']}
        evidence={'analyst_reasoning_without_odds':p['initial_analyst_reasoning'],'archived_context':p['context_sources'],'factual_excerpts':p['reviewed_factual_excerpts']}
        own=pilot.call(folder,'before_consensus',MODEL,{**base,'task':'Forecast using all supplied historical evidence. Numerical human forecasts are withheld. JSON: {"probability": number from 0 to 1, "reason": brief text, "evidence_ids": [source IDs]}.','evidence':evidence},'forecast')
        allowed={s['source_id'] for s in p['human_registry']+p['context_sources']}
        if not isinstance(own.get('evidence_ids'),list) or not set(own['evidence_ids'])<=allowed:raise ValueError('Unknown initial attribution')
        anchor=p['crowd']['probability'];trigger=need_research(own['probability'],anchor)
        pool=[]
        for s in p['context_sources']:
            pool.append({'source_id':s['source_id'],'reviewed':True,'capture_timestamp':s['capture_timestamp'],'text':' '.join(s['published_reasoning'])+' '+(s['context'] or ''),'archive_url':s['archive_url'],'already_shown_initially':True})
        plan=None;found=[]
        if trigger and pool:
            plan=pilot.call(folder,'archive_queries',MODEL,{**base,'task':'Give at most two archive queries checking facts for and against your disagreement. Ask only about information available by the cutoff. JSON: {"queries": [one or two strings]}.','own_estimate':{'source_id':'M1','probability':own['probability']},'crowd':{'source_id':'C1',**p['crowd']},'archive_index':[{'source_id':s['source_id'],'text':s['text']} for s in pool]},'plan')
            found=retrieve(plan['queries'],pool,p['information_cutoff_utc'][:10].replace('-','')+'000000')
        pilot.write(folder/'retrieval.json',{'triggered':trigger,'queries':plan,'retrieved':found,'pool_has_no_unseen_documents':True,'scope':'Search within reviewed cutoff context; cannot establish new discoveries outside this packet.'})
        proposed=pilot.call(folder,'after_consensus',MODEL,{**base,'task':'Compare your estimate with C1. Keep C1 if disagreement is under ten percentage points. Otherwise check supplied archive evidence and counterarguments. Repeated background is not new evidence. Return {"adjustment": delta from -0.05 to 0.05, "evidence_ids": [retrieved A IDs], "new_information": boolean, "counterargument": brief text, "reason": brief text}. No numerical estimates in narrative. Zero adjustment is valid.','own_estimate':{'source_id':'M1','probability':own['probability']},'crowd':{'source_id':'C1',**p['crowd']},'human_registry':p['human_registry'],'all_prior_evidence':evidence,'retrieved':found,'research_triggered':trigger,'archive_gap':'No additional unseen reviewed archive documents exist in this pool.'},'checkpoint_adjustment')
        try:validated=validate_adjustment(proposed,anchor,{s['source_id'] for s in found},trigger)
        except ValueError as exc:
            pilot.write(folder/'validation_failure.json',{'error':str(exc),'proposal':proposed})
            results.append({'snapshot_id':p['snapshot_id'],'status':'blocked_validation','own_estimate':own['probability'],'crowd_probability':anchor,'proposal':proposed,'error':str(exc)});pilot.write(OUT/'forecast_results.json',results);continue
        result={'snapshot_id':p['snapshot_id'],'information_cutoff_utc':p['information_cutoff_utc'],'model_release_precedes_cutoff':p['model_release_precedes_cutoff'],'own_estimate':own['probability'],'initial_reason':own['reason'],'crowd_probability':anchor,'crowd_observed_at':p['crowd']['observed_at_utc'],'disagreement_percentage_points':round((own['probability']-anchor)*100,8),'research_triggered':trigger,'proposal':validated,'status':'completed_pending_semantic_review','forecast_kind':p['forecast_kind']}
        results.append(result);pilot.write(OUT/'forecast_results.json',results)
    print('Completed records:',len(results),flush=True)

if __name__=='__main__':run()
