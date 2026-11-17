"""Three free small-active models, shared pre-election evidence; labels excluded."""
import copy
import json
from pathlib import Path
import pilot
from short_forecast_prompt import SYSTEM
from guarded_consensus import need_research,retrieve,validate_adjustment
from explained_checkpoint_rerun import TASK,SCHEMA,validate_explanation,CORE

ROOT=pilot.ROOT
OUT=ROOT/'runs/senate-three-models-2026-11-17'

def make_packet():
    original=next(r for r in pilot.read(ROOT/'data/acquisition/original_question_versions.json') if r['round']=='2026-10-25')
    q=next(q for q in original['selected_question_versions'] if q['id']=='CONTROLS-2026-D')
    reviews=pilot.read(ROOT/'data/social_reconstruction/reviews.json')
    d=next(r for r in reviews if r['event_id']==q['id'] and r['review_status']=='approved_archived_forecast_with_published_rationale')
    poll=next(r for r in reviews if r['event_id']==q['id'] and r['review_status']=='approved_archived_poll_data_not_probability')
    h={'source_id':'H1','origin':'analyst_model_forecast','author':'Decision Desk HQ','reported_probability':d['prediction']['probability'],'reported_event':d['prediction']['predicted_event'],'publication_date':d['prediction']['release_date'],'archive_url':d['archive_url'],'capture_timestamp':d['capture_timestamp'],'payload_sha256':d['payload_sha256'],'published_reasoning':d['published_rationale'],'limitations':d['reasoning_gaps_and_limits'],'exact_target_equivalence_verified':False}
    a={'source_id':'A1','author':'YouGov America','publication_date':'2026-10-06','archive_url':poll['archive_url'],'capture_timestamp':poll['capture_timestamp'],'payload_sha256':poll['payload_sha256'],'poll_vote_shares_percent':poll['poll_vote_shares_percent'],'limitations':poll['reasoning_gaps_and_limits']}
    initial_h={k:h[k] for k in ['source_id','author','publication_date','archive_url','capture_timestamp','payload_sha256','limitations']}
    # Withhold both the explicit probability and numeric seat projection.
    initial_h['published_reasoning']=[r for r in h['published_reasoning'] if r['type']!='reported_model_projection']
    initial_h['limitations']=[text.replace('57%', 'the reported probability') for text in initial_h['limitations']]
    initial={'analyst_inputs_without_numeric_forecasts':[initial_h],'polling_context':[a]}
    for s in [h,a]:
        if s['capture_timestamp']>='20261025000000':raise ValueError('Source after cutoff')
    if original['commit_timestamp']>='2026-10-25T00:15:00Z':raise ValueError('Question file not available by forecast')
    return {'event_id':q['id'],'question':q['question'],'resolution_criteria':q['market_info_resolution_criteria'],'information_cutoff_utc':'2026-10-25T00:00:00+00:00','simulated_forecast_utc':'2026-10-25T00:15:00+00:00','definition_commit':original['commit_sha'],'definition_source_url':original['source_url'],'initial_evidence':initial,'human_registry':[h],'archive_context':[a],'crowd':{'source_id':'C1','probability':float(q['freeze_datetime_value']),'observed_at_utc':q['freeze_datetime'],'type':'ForecastBench-recorded Kalshi market price, not expert consensus','native_history_independently_archived':False},'limitations':['Sparse evidence, not a representative expert panel.','Market baseline is sixteen days old; DDHQ forecast is from July and polls from early October.','DDHQ uses market inputs and is not independent of the market baseline.','No model serving checkpoint is independently attested.','Poll vote shares are not event probabilities.']}

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    candidates=pilot.read(ROOT/'data/acquisition/three_free_candidates.json')
    catalog=pilot.get('https://openrouter.ai/api/v1/models')['data']
    p=make_packet();pilot.write(OUT/'packet.json',p);pilot.SYSTEM=SYSTEM
    results=[]
    for c in candidates:
        model=c['model_id'];folder=OUT/model.split('/')[0];folder.mkdir(exist_ok=True)
        m=next((m for m in catalog if m['id']==model),None)
        if not m or not model.endswith(':free') or any(float(m['pricing'][k])!=0 for k in ['prompt','completion']):raise RuntimeError('Required free route unavailable')
        if c['release_date']>='2026-10-25':raise ValueError('Model release after simulated forecast')
        pilot.write(folder/'model_metadata.json',{'checked_at':pilot.now(),'catalog':m,'developer_record':c,'historical_weights_attested':False})
        base={k:p[k] for k in ['event_id','question','resolution_criteria','information_cutoff_utc','simulated_forecast_utc']}
        try:
            own=pilot.call(folder,'before_consensus',model,{**base,'task':'Forecast the exact Democratic-control event from these historical sources. Poll shares are not probabilities. Return {"probability": number from 0 to 1, "reason": brief text, "evidence_ids": [source IDs]}. Numerical analyst forecasts and the market baseline are withheld.','evidence':p['initial_evidence']},'forecast')
            if not isinstance(own.get('evidence_ids'),list) or not set(own['evidence_ids'])<={'H1','A1'}:raise ValueError('Unknown initial evidence ID')
            anchor=p['crowd']['probability'];trigger=need_research(own['probability'],anchor)
            pool=[{'source_id':'A1','reviewed':True,'capture_timestamp':p['archive_context'][0]['capture_timestamp'],'archive_url':p['archive_context'][0]['archive_url'],'text':'YouGov Senate polling vote shares in Texas Ohio Kansas Michigan Nebraska New Hampshire Florida. '+json.dumps(p['archive_context'][0]['poll_vote_shares_percent']),'already_supplied_initially':True}]
            plan=None;found=[]
            if trigger:
                plan=pilot.call(folder,'archive_queries',model,{**base,'task':'Give at most two queries about missing facts supporting and opposing the forecast. Use only facts available by the cutoff. JSON: {"queries": [one or two strings]}.','own_estimate':{'source_id':'M1','probability':own['probability']},'crowd':p['crowd'],'archive_index':pool},'plan')
                found=retrieve(plan['queries'],pool,'20261025000000')
            pilot.write(folder/'retrieval.json',{'triggered':trigger,'queries':plan,'retrieved':found,'no_unseen_archival_documents':True})
            proposal=pilot.call(folder,'after_consensus',model,{**base,'task':TASK,'output_schema':SCHEMA,'own_estimate':{'source_id':'M1','probability':own['probability'],'previous_reason':own['reason']},'crowd':p['crowd'],'human_registry':p['human_registry'],'all_prior_evidence':p['initial_evidence'],'retrieved':found,'research_triggered':trigger,'archive_gap':'No unseen archive documents. A1 polls and H1 reasoning were previously supplied; C1 market price and H1 Republican probability are newly displayed. H1 forecasts Republicans, not the exact target; do not automatically complement it.'},'explained_update')
            errors=[]
            try:validate_explanation(proposal,own['probability'],anchor,{'H1','A1','C1'})
            except (ValueError,KeyError,TypeError) as exc:errors.append(str(exc))
            try:validate_adjustment({k:proposal.get(k) for k in CORE},anchor,{s['source_id'] for s in found},trigger)
            except (ValueError,KeyError,TypeError) as exc:errors.append(str(exc))
            result={'model_id':model,'status':'completed_pending_review','own_estimate':own['probability'],'initial_reason':own['reason'],'crowd_probability':anchor,'proposal':proposal,'validation_errors':errors,'research_triggered':trigger,'model_release_precedes_cutoff':True,'forecast_kind':'AI before numeric consensus; analyst reasoning already visible'}
        except (RuntimeError,ValueError,KeyError,TypeError) as exc:
            result={'model_id':model,'status':'blocked','error_type':type(exc).__name__,'error':str(exc)}
        results.append(result);pilot.write(OUT/'forecast_results.json',results)
        print(model,result['status'],result.get('own_estimate'),flush=True)
    print('Finished model records:',len(results),flush=True)

if __name__=='__main__':run()
