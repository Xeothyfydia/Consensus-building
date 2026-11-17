"""Review and score the completed corrected shared-event comparison."""
import hashlib
import json
from pathlib import Path
import pilot

ROOT=pilot.ROOT
OUT=ROOT/'runs/senate-three-models-corrected-2026-11-17'
NAMES={'cohere':'Cohere North Mini Code','nvidia':'NVIDIA Nemotron 3.5 Lightning','recursive':'Recursive Flint'}

def main():
    records=pilot.read(OUT/'forecast_results.json')
    if len(records)!=3:raise ValueError('Wait until all three models finish')
    packet=pilot.read(OUT/'packet.json');anchor=packet['crowd']['probability'];reviews=[]
    for record in records:
        model=record['model_id'];folder=OUT/model.split('/')[0]
        initial_path=folder/'before_consensus.json';initial=pilot.read(initial_path) if initial_path.exists() else {}
        own=initial.get('output',{}).get('probability')
        raw=record.get('proposed_output');candidate=raw.get('probability') if raw else None
        same=pilot.valid_probability(candidate) and abs(candidate-anchor)<1e-9
        reviews.append({'model_id':model,'name':NAMES[model.split('/')[0]],'status':record['status'],'initial_probability':own if pilot.valid_probability(own) else None,'crowd_probability':anchor,'naive_blend':(own+anchor)/2 if pilot.valid_probability(own) else None,'raw_proposed_probability':candidate if pilot.valid_probability(candidate) else None,'accepted_final_probability':anchor,'raw_output':raw,'validation_errors':record.get('validation_errors',[]),'proposal_accepted':same and not record.get('validation_errors') and record['status']=='completed_pending_semantic_review','controller_override':not(same and not record.get('validation_errors') and record['status']=='completed_pending_semantic_review'),'review':'Accept unchanged crowd forecast; no newly retrieved evidence was claimed.' if same else 'No supported new-case evidence established; retain crowd and preserve raw/missing proposal separately.','initial_reason':initial.get('output',{}).get('reason'),'post_hoc_same_event':True})
    pilot.write(OUT/'semantic_review.json',reviews)
    # Separate label file is read only after forecasts and the acceptance rule.
    label_path=ROOT/'data/retrospective-candidates/current_events_shortlist.json'
    matches=[r for r in pilot.read(label_path)['questions'] if str(r['question']['id'])=='CONTROLS-2026-D' and r['question']['source']=='kalshi']
    if len(matches)!=1:raise ValueError('Unique outcome required')
    resolution=matches[0]['resolution']
    if resolution.get('resolved') is not True or type(resolution.get('resolved_to')) not in (int,float) or resolution['resolved_to'] not in (0,1):raise ValueError('Event not confirmed resolved; do not compute Brier')
    outcome=resolution['resolved_to']
    for row in reviews:
        row['brier_scores']={k:(None if row[k] is None else round((row[k]-outcome)**2,10)) for k in ['initial_probability','crowd_probability','naive_blend','raw_proposed_probability','accepted_final_probability']}
    stage_usage={}
    for stage in ['senate-three-models-2026-11-17','senate-three-models-flat-2026-11-17','senate-three-models-corrected-2026-11-17']:
        responses={};errors=[]
        for file in (ROOT/'runs'/stage).glob('*/*.json'):
            obj=pilot.read(file)
            if isinstance(obj,dict):
                for attempt in obj.get('attempts',[]):
                    if attempt.get('response_id'):responses[attempt['response_id']]=attempt
                    if attempt.get('error_type') or attempt.get('http_status'):errors.append({k:attempt[k] for k in ['error_type','http_status'] if k in attempt})
        stage_usage[stage]={'completed_api_responses':len(responses),'failure_entries':errors,'reported_inference_cost':sum(float(a.get('usage',{}).get('cost') or 0) for a in responses.values())}
    output={'event_id':'CONTROLS-2026-D','simulated_forecast_utc':packet['simulated_forecast_utc'],'outcome':outcome,'resolution_record':resolution,'label_file_sha256':hashlib.sha256(label_path.read_bytes()).hexdigest(),'packet_sha256':hashlib.sha256((OUT/'packet.json').read_bytes()).hexdigest(),'independent_event_count':1,'model_count':3,'rows':reviews,'stage_usage':stage_usage,'limitations':packet['limitations']+['Results are from one event; model outputs are not independent event samples.','Provider-specific thinking settings differ; all corrected calls use the same maximum token budget.','Preliminary passes contain a masked-probability leak and must not be used as the primary comparison.']}
    pilot.write(OUT/'scores.json',output)
    def pct(v):return 'Missing' if v is None else f'{v*100:.1f}%'
    def b(v):return '—' if v is None else f'{v:.6f}'
    lines=['# Three free models: shared Senate-control test','',f"Simulated forecast: October 25, 2026, 00:15 UTC. Evidence cutoff: 00:00 UTC. The benchmark records outcome **{'YES' if outcome else 'NO'}**, resolution date {resolution.get('resolution_date')}. All three original model releases precede the forecast. This is a different event from NRSC; scores must not be compared across those events as a model ranking.",'','| Model | Initial AI | Market consensus | Naive blend | Raw updated AI | Accepted final |','|---|---:|---:|---:|---:|---:|']
    for r in reviews:lines.append('| '+r['name']+' | '+' | '.join(pct(r[k]) for k in ['initial_probability','crowd_probability','naive_blend','raw_proposed_probability','accepted_final_probability'])+' |')
    lines+=['','## Brier scores','','Lower is better. Naive blend is the equal-weight mean of the initial AI forecast and the market consensus.','','| Model | Initial AI | Market consensus | Naive blend | Raw updated AI | Accepted final |','|---|---:|---:|---:|---:|---:|']
    for r in reviews:lines.append('| '+r['name']+' | '+' | '.join(b(r['brier_scores'][k]) for k in ['initial_probability','crowd_probability','naive_blend','raw_proposed_probability','accepted_final_probability'])+' |')
    lines+=['','## Model selection and timing','','- Cohere North Mini Code: about 3B active, June 9 public release. No explicit training cutoff was found in its inspected developer card.','- NVIDIA Nemotron 3.5 Lightning: about 3B active, August 11 release; declared post-training cutoff May 2026.','- Recursive Flint: about 2.5B active, October 21 release; stated knowledge cutoff June 2026.','','A release before the forecast bounds the original released checkpoint, not an unverified current hosted alias. No hosted weights were independently attested. All endpoints were checked to have zero input/output prices; paid fallbacks were forbidden. Health and developer-card provenance are in data/acquisition/three_free_candidates.json.','','## Evidence and procedure','','The packet contains DDHQ July model inputs/reasoning and an archived YouGov October poll post. Initial calls withhold DDHQ numerical forecasts and the Kalshi baseline. Thus initial AI is not independent of human analysis. The market estimate is 61% from October 9, sixteen days old. DDHQ predicts Republican control, with a different event definition and an older date; no automatic complement is taken. Poll shares are not Senate-control probabilities. Sources are sparse and DDHQ uses markets, so this is not representative independent expert consensus.','','The post-consensus task asks for a small bounded adjustment and a short source-cited explanation. No unseen archived material exists in the pool. Keeping the anchor is a conservative procedural outcome, not proof that the model discovered overlooked data.','','## Corrections and failures retained','','The detailed pass exhausted the 3,500-token budget. The first flat pass revealed that Flint requires reasoning and that the DDHQ probability remained in a limitations note. Those passes are retained as diagnostics. The corrected primary pass removes the stray number, uses fresh calls for all models, a flat schema and an 8,192-token cap. Thinking is requested off for Cohere/Lightning and must remain on for Flint. No outcome labels were loaded before these corrections and forecasts completed.','','## Explanations','']
    for r in reviews:
        lines+=[f"### {r['name']}",'',f"Initial: {r['initial_reason']}",'',f"Update: {(r['raw_output'] or {}).get('reason', (r['raw_output'] or {}).get('brief_reason','Missing'))}",'',f"Counterargument: {(r['raw_output'] or {}).get('counterargument','Missing')}",'',f"Validation errors: {r['validation_errors']}. Review: {r['review']}",'']
    lines+=['## Usage and limits','',f"Corrected pass usage: {stage_usage['senate-three-models-corrected-2026-11-17']}",'','Earlier failures and token-budget experiments are reported separately in scores.json. All source packets, requests, raw outputs and review decisions are retained under runs/. This is one convenience-selected event with a stale numerical baseline; it cannot establish general accuracy, calibration or superiority of a model family.']
    (ROOT/'THREE_MODEL_SENATE_RESULTS.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'outcome':outcome,'rows':[{k:r[k] for k in ['name','initial_probability','naive_blend','raw_proposed_probability','brier_scores']} for r in reviews],'usage':stage_usage['senate-three-models-corrected-2026-11-17']},indent=2))

if __name__=='__main__':main()
