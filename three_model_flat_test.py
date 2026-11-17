"""Common compact rerun with explicit larger budgets; preserve earlier failures."""
import json
import math
import pilot
from short_forecast_prompt import SYSTEM
from three_model_senate_test import make_packet

ROOT=pilot.ROOT
OUT=ROOT/'runs/senate-three-models-corrected-2026-11-17'


def validate_flat(obj,allowed,anchor=None,own=None):
    if not isinstance(obj,dict) or not pilot.valid_probability(obj.get('probability')):raise ValueError('Invalid fractional probability')
    ids=obj.get('evidence_ids')
    if not isinstance(ids,list) or not all(isinstance(i,str) and i in allowed for i in ids):raise ValueError('Unknown source attribution')
    if not isinstance(obj.get('reason'),str) or not obj['reason'].strip():raise ValueError('Missing reason')
    if anchor is not None:
        if abs(obj['probability']-anchor)>.05+1e-9:raise ValueError('Proposed final exceeds adjustment cap')
        if abs(own-anchor)<.1-1e-9 and abs(obj['probability']-anchor)>1e-9:raise ValueError('Small disagreement must retain anchor')
        if obj.get('update_type') not in ['new_evidence','reweighted_existing_evidence','consensus_only','no_update']:raise ValueError('Invalid update category')
        if not isinstance(obj.get('counterargument'),str):raise ValueError('Missing counterargument')
    return obj


def run():
    OUT.mkdir(parents=True,exist_ok=True)
    candidates=pilot.read(ROOT/'data/acquisition/three_free_candidates.json')
    catalog=pilot.get('https://openrouter.ai/api/v1/models')['data']
    p=make_packet();pilot.write(OUT/'packet.json',p);pilot.SYSTEM=SYSTEM
    results=[]
    for c in candidates:
        model=c['model_id'];folder=OUT/model.split('/')[0];folder.mkdir(exist_ok=True)
        m=next(m for m in catalog if m['id']==model)
        if not model.endswith(':free') or any(float(m['pricing'][k])!=0 for k in ['prompt','completion']):raise RuntimeError('Non-free route refused')
        reasoning={'enabled':True,'exclude':True} if model.startswith('recursive/') else {'enabled':False}
        pilot.write(folder/'model_metadata.json',{'model':m,'developer_record':c,'request_max_tokens':8192,'reasoning_request':reasoning,'historical_weights_attested':False})
        base={k:p[k] for k in ['event_id','question','resolution_criteria','information_cutoff_utc','simulated_forecast_utc']}
        try:
            own=pilot.call(folder,'before_consensus',model,{**base,'task':'Forecast the exact event. Poll shares are not probabilities. Return only JSON with probability (fraction from zero to one), evidence_ids, and a brief reason.','evidence':p['initial_evidence']},'forecast',max_tokens=8192,reasoning=reasoning)
            validate_flat(own,{'H1','A1'})
            proposed=pilot.call(folder,'after_consensus',model,{**base,'task':'Give a final probability within five percentage points of C1. If M1 differs from C1 by under ten points, keep C1. Otherwise re-examine this evidence; repeated facts are not new. Return exactly these JSON keys: probability (number), evidence_ids (list), update_type (new_evidence/reweighted_existing_evidence/consensus_only/no_update), reason (brief text), counterargument (brief text). Explain the shift from M1, citing specific source facts. All probabilities are fractions. No private deliberation.','own_estimate':{'source_id':'M1','probability':own['probability'],'reason':own['reason']},'crowd':p['crowd'],'human_registry':p['human_registry'],'all_prior_evidence':p['initial_evidence'],'research_limits':'Only previously supplied archive material; no unseen documents. C1 and H1 numerical forecasts are newly displayed. H1 predicts Republicans and is not an exact-target Democratic probability.'},'forecast',max_tokens=8192,reasoning=reasoning)
            errors=[]
            try:validate_flat(proposed,{'H1','A1','C1'},p['crowd']['probability'],own['probability'])
            except ValueError as exc:errors.append(str(exc))
            result={'model_id':model,'status':'completed_pending_semantic_review','own_estimate':own['probability'],'initial_output':own,'crowd_probability':p['crowd']['probability'],'proposed_output':proposed,'validation_errors':errors,'model_release_precedes_forecast':c['release_date']<'2026-10-25','fresh_initial_and_update_requests':True}
        except (RuntimeError,ValueError,KeyError,TypeError) as exc:result={'model_id':model,'status':'blocked','error':str(exc),'error_type':type(exc).__name__}
        results.append(result);pilot.write(OUT/'forecast_results.json',results)
        print(model,result['status'],result.get('own_estimate'),flush=True)
    print('Finished flat test:',len(results),flush=True)

if __name__=='__main__':run()
