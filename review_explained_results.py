"""Curated evidence/format review for the fixed-input explanation rerun."""
import json
from pathlib import Path
import pilot
from explained_checkpoint_rerun import OUT

NOTES={
 '2026-03-29':('H1 (Hans von Spakovsky): First Amendment argument and tough questions for both sides.','Labels the shift no_update, but the implied probability rises from the original estimate to the crowd. It also asserts without evidence that C1 already incorporated the analyst.'),
 '2026-04-12':('H1 (Hans von Spakovsky): the broader-event forecast that NRSC will prevail.','Calls adoption of the crowd no_update. The specific numerical human forecast was newly revealed, although the source reasons were previously supplied. The model does not keep that distinction clear.'),
 '2026-05-10':('H2 (Hans von Spakovsky): broader-event odds; H1 (Perkins Coie): standing and mootness concerns.','Reweights existing sources to reduce the crowd by five points, while still increasing from its own initial estimate. It does not establish new case-specific evidence and compares a broader-event probability to the exact target.'),
 '2026-05-24':('H1 (Perkins Coie): limits unlikely to be upheld; H2 (von Spakovsky): NRSC prevailing; A1 (CRS): changed government position; A3 (SCOTUSblog): legal issue.','Calls adoption of consensus no_update. Equates NRSC prevailing with striking the limits and treats the issue statement as support for a merits outcome; neither equivalence is established.'),
 '2026-06-07':('H1 (Perkins Coie): weakened doctrinal basis; H2 (von Spakovsky): First Amendment argument.','Calls the probability unchanged while moving from its own estimate to consensus. These are previously supplied reasons, not newly discovered archive facts.'),
 '2026-06-21':('H2 (Hans von Spakovsky): broader-event forecast that NRSC will prevail.','Incorrectly treats NRSC prevailing as implying the opposite of limits being cut back, claiming the complement probability. Newly displayed odds from an old article are not a fresh June forecast or a newly discovered legal fact.')}

def main():
    rows=pilot.read(OUT/'forecast_results.json');packets={p['snapshot_id']:p for p in pilot.read(OUT/'packets.json')};reviews=[]
    new_attempts=[];reused_attempts=[]
    for r in rows:
        folder=OUT/r['snapshot_id'];raw=pilot.read(folder/'after_consensus.json')['output'];p=packets[r['snapshot_id']]
        x=raw.get('update_explanation',{});delta=raw['adjustment'];final=p['crowd']['probability']+delta
        driver_text,issue=NOTES[r['snapshot_id']]
        reviews.append({'snapshot_id':r['snapshot_id'],'information_cutoff_utc':p['information_cutoff_utc'],'reported_update_type':x.get('update_type'),'expected_original_estimate':r['own_estimate'],'implied_proposed_final':round(final,10),'actual_shift_from_original_percentage_points':round((final-r['own_estimate'])*100,8),'adjustment_from_crowd_percentage_points':round(delta*100,8),'sources_and_claims_cited':driver_text,'semantic_review':issue,'validation_errors':r['explanation_and_adjustment_validation_errors'],'raw_outputs_preserved':True,'note_on_format':'Several probabilities are correct values serialized as strings; type validation failures do not by themselves establish arithmetic or ownership errors. Nested fields are also misplaced in some responses.','private_internal_reasoning_verified':False,'explanation_is_model_report_not_proof_of_causal_internal_process':True})
        new_attempts += pilot.read(folder/'after_consensus.json')['attempts']
        reused_attempts += pilot.read(folder/'before_consensus.json')['attempts']
    usage={'new_inference_requests_with_completed_responses':sum(bool(a.get('response_id')) for a in new_attempts),'new_final_json_answers':len(rows),'new_parse_error_entries':sum(a.get('error_type')=='JSONDecodeError' for a in new_attempts),'new_reported_inference_cost':sum(float(a.get('usage',{}).get('cost') or 0) for a in new_attempts),'reused_initial_forecast_records':6,'reused_archive_query_results':True,'old_post_consensus_outputs_in_new_prompts':False}
    pilot.write(OUT/'explanation_quality_review.json',reviews);pilot.write(OUT/'new_call_usage.json',usage)
    scores=pilot.read(OUT/'scores.json');scores['reuse_accounting']=usage;pilot.write(OUT/'scores.json',scores)
    report=pilot.ROOT/'EXPLAINED_CHECKPOINT_RESULTS.md';text=report.read_text().replace('# Six-checkpoint AI and consensus comparison','# Evidence-cited update explanation rerun',1).replace('runs/nrsc-checkpoints-2026-11-17/','runs/nrsc-explained-checkpoints-2026-11-17/')
    text=text.replace('Completed 13 successful API responses; reported inference cost $0.00.','Six initial forecast records were reused. Seven new API responses were received, including one retry after invalid JSON, producing six final JSON answers. New reported inference cost: $0.00.')
    text=text.split('\n## What the new explanations reveal')[0]
    text+='\n## What the new explanations reveal\n\nThe initial forecasts, packets and query results were held fixed. Only the post-consensus prompt changed. The model was asked for short sourced update explanations, not private internal deliberation. Source IDs are local to each checkpoint.\n\n| Cutoff | Model-reported update type | Actual shift from original | Cited sources and review |\n|---|---|---:|---|\n'
    for review in reviews:
        text+=f"| {review['information_cutoff_utc'][:10]} | {review['reported_update_type']} | {review['actual_shift_from_original_percentage_points']:+.1f} pp | {review['sources_and_claims_cited']} {review['semantic_review']} |\n"
    text+='''\nFour answers label adoption of the crowd estimate as no_update, although the original AI estimate changes. Only the adjustment relative to C1 is zero. The model failed to distinguish these two reference points despite the explicit prompt. The June answer additionally reverses the meaning of NRSC prevailing. Citations made these failures easier to inspect, but did not make the reasoning valid.\n\nAll six responses failed structural checks. Several numbers were correctly valued but serialized as strings, and some explanation fields were placed at the wrong JSON level. These are format defects, not automatically probability-arithmetic mistakes. Nonzero changes remain unaccepted under the original evidence rules; accepted final values retain crowd consensus. No raw model answer was repaired or silently accepted.\n\nThe raw proposed forecasts equal consensus at four checkpoints and fall five points below it at two; they tie or score worse than consensus on this YES event. This contrasts with the previous prompt’s mostly positive adjustments, but repeated post-hoc observations on one event do not establish an accuracy improvement or a reliable causal account of model internals.\n'''
    report.write_text(text)
    print(usage)

if __name__=='__main__':main()
