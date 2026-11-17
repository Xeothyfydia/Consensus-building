"""Isolate the explanation-prompt change with fixed initial forecasts and evidence."""
import hashlib
import json
import shutil
import pilot
from retrospective_diagnostic import MODEL
from short_forecast_prompt import SYSTEM
from guarded_consensus import validate_adjustment

ROOT=pilot.ROOT
SOURCE=ROOT/'runs/nrsc-checkpoints-2026-11-17'
OUT=ROOT/'runs/nrsc-explained-checkpoints-2026-11-17'
CORE=['adjustment','evidence_ids','new_information','counterargument','reason']
TASK='''Compare M1 with C1. Keep C1 unless relevant new archive evidence justifies a change, at most five percentage points. Give a brief sourced update explanation, not private deliberation. Copy M1 and C1 exactly. proposed_final equals C1 plus adjustment. Classify the shift from M1 as new_evidence, reweighted_existing_evidence, consensus_only, or no_update. Cite source IDs and specific facts. Say whether each fact was already supplied. Consensus alone is not new evidence. Numbers belong in numeric fields. Return only the specified JSON.'''
SCHEMA={'adjustment':'number from -0.05 to 0.05','evidence_ids':['retrieved A IDs, or empty'],'new_information':'boolean','counterargument':'brief text','reason':'brief text','update_explanation':{'original_estimate':'copy M1 probability','consensus_estimate':'copy C1 probability','proposed_final_estimate':'C1 plus adjustment','update_type':'new_evidence | reweighted_existing_evidence | consensus_only | no_update','drivers':[{'source_id':'H, A or C1 ID','specific_fact':'brief source-backed fact','already_supplied_before_consensus':'boolean','change_in_assessment':'brief effect on assessment'}],'what_changed':'brief explanation; mention consensus-only influence if applicable'}}

def validate_explanation(obj,own,anchor,known_ids):
    x=obj['update_explanation']
    if not isinstance(x,dict) or set(x)!=set(SCHEMA['update_explanation']):raise ValueError('Explanation schema mismatch')
    for key,expected in [('original_estimate',own),('consensus_estimate',anchor),('proposed_final_estimate',anchor+obj['adjustment'])]:
        if not pilot.valid_probability(x.get(key)) or abs(x[key]-expected)>1e-8:raise ValueError('Estimate ownership or final arithmetic mismatch')
    if x['update_type'] not in ['new_evidence','reweighted_existing_evidence','consensus_only','no_update']:raise ValueError('Invalid update category')
    if not isinstance(x['drivers'],list):raise ValueError('Drivers must be a list')
    for d in x['drivers']:
        if set(d)!={'source_id','specific_fact','already_supplied_before_consensus','change_in_assessment'} or d['source_id'] not in known_ids:raise ValueError('Unknown attribution')
        if type(d['already_supplied_before_consensus']) is not bool:raise ValueError('Invalid prior-exposure flag')
        if not all(isinstance(d[k],str) and d[k].strip() for k in ['specific_fact','change_in_assessment']):raise ValueError('Missing specific fact or effect')
        if d['source_id']=='C1' and d['already_supplied_before_consensus']:raise ValueError('Crowd number was not supplied initially')
        if d['source_id'].startswith('A') and not d['already_supplied_before_consensus']:raise ValueError('Archived context was already supplied')
        # H sources mix previously supplied reasoning and newly revealed odds;
        # a fact-specific human exposure claim requires semantic review.
    if x['update_type']=='no_update' and abs(x['proposed_final_estimate']-own)>1e-8:raise ValueError('Claims no update despite changing probability')
    if x['update_type']=='new_evidence' and x['drivers'] and all(d['already_supplied_before_consensus'] for d in x['drivers']):raise ValueError('Claims new evidence but all cited facts were already supplied')
    return x

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    models=[m for m in pilot.get('https://openrouter.ai/api/v1/models')['data'] if m['id']==MODEL]
    if len(models)!=1 or not MODEL.endswith(':free') or any(float(models[0]['pricing'][k])!=0 for k in ['prompt','completion']):raise RuntimeError('Required free model unavailable')
    pilot.write(OUT/'model_metadata.json',{'checked_at':pilot.now(),'model':models[0]})
    pilot.SYSTEM=SYSTEM
    packets=pilot.read(SOURCE/'packets.json');pilot.write(OUT/'packets.json',packets)
    pilot.write(OUT/'reuse_provenance.json',{'source_run':str(SOURCE.relative_to(ROOT)),'initial_forecasts_and_queries_reused':True,'packets_sha256':hashlib.sha256((SOURCE/'packets.json').read_bytes()).hexdigest(),'new_calls':'Post-consensus explanation only; no earlier post-consensus response enters prompts.'})
    results=[]
    for p in packets:
        folder=OUT/p['snapshot_id'];folder.mkdir(exist_ok=True)
        origin=SOURCE/p['snapshot_id']
        for name in ['before_consensus.json','retrieval.json']:
            shutil.copyfile(origin/name,folder/name)
        own=pilot.read(folder/'before_consensus.json')['output'];retrieval=pilot.read(folder/'retrieval.json');anchor=p['crowd']['probability']
        evidence={'analyst_reasoning_without_odds':p['initial_analyst_reasoning'],'archived_context':p['context_sources'],'factual_excerpts':p['reviewed_factual_excerpts']}
        obj=pilot.call(folder,'after_consensus',MODEL,{'information_cutoff_utc':p['information_cutoff_utc'],'question':p['question'],'resolution_criteria':p['resolution_criteria'],'task':TASK,'output_schema':SCHEMA,'own_estimate':{'source_id':'M1','probability':own['probability'],'previous_reason':own['reason']},'crowd':{'source_id':'C1',**p['crowd']},'human_registry':p['human_registry'],'all_prior_evidence':evidence,'retrieved':retrieval['retrieved'],'research_triggered':retrieval['triggered'],'archive_gap':'No unseen archive documents; all H/A content was supplied before numeric consensus. C1 probability and human numerical odds are newly revealed.'},'explained_update')
        errors=[]
        known={s['source_id'] for s in p['human_registry']+p['context_sources']}|{'C1'}
        try:validate_explanation(obj,own['probability'],anchor,known)
        except (ValueError,KeyError,TypeError) as exc:errors.append(str(exc))
        core={k:obj.get(k) for k in CORE}
        try:validated=validate_adjustment(core,anchor,{r['source_id'] for r in retrieval['retrieved']},retrieval['triggered'])
        except (ValueError,KeyError,TypeError) as exc:errors.append(str(exc));validated=None
        if errors:pilot.write(folder/'validation_failure.json',{'errors':errors,'proposal':obj})
        result={'snapshot_id':p['snapshot_id'],'information_cutoff_utc':p['information_cutoff_utc'],'model_release_precedes_cutoff':p['model_release_precedes_cutoff'],'own_estimate':own['probability'],'crowd_probability':anchor,'status':'blocked_validation' if errors else 'completed_pending_semantic_review','proposal':obj if errors else validated,'update_explanation':obj.get('update_explanation'),'explanation_and_adjustment_validation_errors':errors,'error':'; '.join(errors) if errors else None}
        results.append(result);pilot.write(OUT/'forecast_results.json',results)
    print('Completed explanation records:',len(results),flush=True)

if __name__=='__main__':run()
