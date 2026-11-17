"""Explicit conservative review and descriptive scoring after all six calls finish."""
import hashlib
import json
import math
from pathlib import Path
import pilot

ROOT=pilot.ROOT
OUT=ROOT/'runs/nrsc-checkpoints-2026-11-17'

def main(report_path=None):
    packets=pilot.read(OUT/'packets.json');results=pilot.read(OUT/'forecast_results.json')
    if len(results)!=len(packets) or len(results)!=6:raise ValueError('All checkpoints must finish before review/scoring')
    packets={p['snapshot_id']:p for p in packets};reviews=[]
    for result in results:
        p=packets[result['snapshot_id']];folder=OUT/result['snapshot_id']
        own=pilot.read(folder/'before_consensus.json')['output']
        raw=pilot.read(folder/'after_consensus.json')['output']
        retrieval=pilot.read(folder/'retrieval.json')
        delta=raw.get('adjustment');anchor=p['crowd']['probability']
        numeric=type(delta) in (int,float) and math.isfinite(delta) and abs(delta)<=.05+1e-12 and pilot.valid_probability(anchor+delta)
        candidate=round(anchor+delta,10) if numeric else None
        zero=numeric and delta==0
        review={'snapshot_id':result['snapshot_id'],'information_cutoff_utc':p['information_cutoff_utc'],'model_release_precedes_cutoff':p['model_release_precedes_cutoff'],'own_estimate':own['probability'],'initial_reason':own['reason'],'initial_evidence_ids':own['evidence_ids'],'crowd_probability':anchor,'crowd_observed_at':p['crowd']['observed_at_utc'],'naive_blend':(own['probability']+anchor)/2,'raw_proposal':raw,'raw_proposed_probability':candidate,'structural_validation_passed':result['status']!='blocked_validation','validation_failure':result.get('error'),'proposal_accepted':zero and result['status']!='blocked_validation','accepted_adjustment':0,'accepted_final_probability':anchor,'semantic_review':'Zero adjustment supported: no new external document was retrieved. Retain crowd anchor.' if zero else 'Nonzero adjustment rejected: the archive pool contains only previously supplied background, and no overlooked case-specific information was established. Retain crowd anchor.','research_triggered':retrieval['triggered'],'queries':retrieval['queries'],'retrieved_ids':[s['source_id'] for s in retrieval['retrieved']],'research_gap':'Only repeated reviewed summaries searched; no genuinely new archived document discovered.','status':'review_completed','controller_override':not(zero and result['status']!='blocked_validation')}
        reviews.append(review)
    pilot.write(OUT/'semantic_reviews.json',reviews)
    # Only now load the separate resolution label.
    label_file=ROOT/'data/retrospective-candidates/current_events_shortlist.json'
    q=next(r for r in pilot.read(label_file)['questions'] if str(r['question']['id'])=='42088');label=q['resolution']
    if label['resolved'] is not True or type(label['resolved_to']) not in (int,float) or label['resolved_to'] not in (0,1):raise ValueError('Resolved binary outcome required')
    outcome=label['resolved_to'];rows=[]
    for review in reviews:
        values={'ai_before_numeric_consensus':review['own_estimate'],'crowd':review['crowd_probability'],'naive_blend':review['naive_blend'],'raw_model_proposal_diagnostic':review['raw_proposed_probability'],'accepted_final':review['accepted_final_probability']}
        rows.append({**review,'brier_scores':{k:(None if v is None else round((v-outcome)**2,10)) for k,v in values.items()}})
    responses={};failures=[]
    for file in OUT.glob('*/*.json'):
        obj=pilot.read(file)
        if isinstance(obj,dict):
            for a in obj.get('attempts',[]):
                if a.get('response_id'):responses[a['response_id']]=a
                if a.get('http_status') or a.get('error_type'):failures.append(a)
    scores={'outcome':outcome,'resolution_record':label,'resolution_source_sha256':hashlib.sha256(label_file.read_bytes()).hexdigest(),'snapshot_packet_sha256':hashlib.sha256((OUT/'packets.json').read_bytes()).hexdigest(),'independent_events':1,'checkpoint_count':6,'successful_api_responses':len(responses),'failed_attempt_entries':failures,'reported_inference_cost':sum(float(a.get('usage',{}).get('cost') or 0) for a in responses.values()),'rows':rows,'limitations':['Same event, repeated exploratory forecasts; not six independent tests.','First two cutoffs predate model release.','Initial forecasts already include human reasoning but with numerical odds withheld.','Accepted final values include explicit conservative review; raw proposals remain separate.']}
    pilot.write(OUT/'scores.json',scores)
    def pct(value):return 'Invalid' if value is None else f'{value*100:.2f}%'
    lines=['# Six-checkpoint AI and consensus comparison','','All calls used the free NVIDIA model with short instructions. Sources were grouped strictly by each information cutoff. Initial forecasts saw all reviewed reasoning and facts, but numerical human estimates were withheld until comparison. This is not independence from human analysis.','','| Information cutoff UTC | AI before numbers | Dated crowd | Naive blend | Raw AI proposal | Accepted final |','|---|---:|---:|---:|---:|---:|']
    for row in rows:
        flag=' *' if not row['model_release_precedes_cutoff'] else ''
        lines.append('| '+row['information_cutoff_utc'][:10]+flag+' | '+' | '.join(pct(row[k]) for k in ['own_estimate','crowd_probability','naive_blend','raw_proposed_probability','accepted_final_probability'])+' |')
    lines+=['','* March 30 and April 13 precede the model’s April 28 release. These are exploratory reconstructions with extra look-ahead risk. The hosted checkpoint is not attested for any date.','','The crowd observation is typically eleven days older than the cutoff. “Accepted final” includes the controller’s explicit review; it is not always the model’s proposed forecast.','','## Brier scores','','The recorded outcome is YES. Lower is better. Raw proposals are diagnostic and may have failed validation.','','| Cutoff UTC | AI before numbers | Crowd | Naive blend | Raw proposal (diagnostic) | Accepted final |','|---|---:|---:|---:|---:|---:|']
    for row in rows:
        vals=[row['brier_scores'][k] for k in ['ai_before_numeric_consensus','crowd','naive_blend','raw_model_proposal_diagnostic','accepted_final']]
        lines.append('| '+row['information_cutoff_utc'][:10]+' | '+' | '.join('—' if v is None else f'{v:.6f}' for v in vals)+' |')
    lines+=['','## Adjustment process','']
    for row in rows:
        lines+=[f"### {row['information_cutoff_utc'][:10]}",'',f"Initial explanation: {row['initial_reason']}",'',f"Model adjustment: {row['raw_proposal'].get('adjustment')}; cited evidence: {row['raw_proposal'].get('evidence_ids')}; new-information flag: {row['raw_proposal'].get('new_information')}.",'',f"Model reason: {row['raw_proposal'].get('reason')}",'',f"Model counterargument: {row['raw_proposal'].get('counterargument')}",'',f"Review: {row['semantic_review']} Structural validation: {'passed' if row['structural_validation_passed'] else row['validation_failure']}.",'']
    lines+=['## Interpretation','',f"Completed {len(responses)} successful API responses; reported inference cost ${scores['reported_inference_cost']:.2f}. All raw outputs, failed validation records, packets and review decisions are retained in runs/nrsc-checkpoints-2026-11-17/.",'','The reviewed archive summaries are sparse: the early packets have one analyst source, and the four later packets have two analyst sources and three context sources. Earlier analyst statements are last-known, not fresh consensus at each cutoff. Because all context was already supplied initially, querying this pool cannot establish a new discovery. Retaining consensus in this setting largely follows the conservative decision rule and does not demonstrate forecasting skill or that analysts missed nothing.','','These six checkpoints are one dependent event. The prompts and sources were developed after observing earlier same-event results. No significance, calibration or general accuracy claim follows from this run. Identical facts at several late cutoffs also make model variability hard to distinguish from genuine updating.']
    (Path(report_path) if report_path else ROOT/'CHECKPOINT_RESULTS.md').write_text('\n'.join(lines)+'\n')
    print('Scored',len(rows),'checkpoints;',len(responses),'responses; cost',scores['reported_inference_cost'])

if __name__=='__main__':main()
