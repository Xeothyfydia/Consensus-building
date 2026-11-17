"""Review raw paid forecasts separately from controller retention, then score."""
import hashlib
import json
import statistics
import pilot
from paid_checkpoint_test import OUT,MODELS,CAP_USD

ROOT=pilot.ROOT
NAMES={'llama31':'Llama 3.1 8B','gemma3':'Gemma 3 12B','nemotron3':'Nemotron 3 Nano (text)','gpt41mini':'GPT-4.1 mini (dated)'}


def main():
    source=OUT/'forecast_results.json';records=pilot.read(source)
    if len(records)!=24:raise ValueError('All checkpoint attempts must finish before scoring')
    packets={p['snapshot_id']:p for p in pilot.read(OUT/'packets.json')}
    reviewed=[]
    for r in records:
        p=packets[r['snapshot_id']];own=(r.get('initial_output') or {}).get('probability');raw=r.get('proposed_output') or {};proposed=raw.get('probability');anchor=r['crowd_probability']
        known={s['source_id'] for s in p['human_registry']+p['context_sources']}|{'C1','M1'}
        unknown=[i for i in raw.get('evidence_ids',[]) if i not in known]
        available=pilot.valid_probability(proposed)
        gate=available and pilot.valid_probability(own) and abs(own-anchor)<.1-1e-9 and abs(proposed-anchor)>1e-9
        cap=available and abs(proposed-anchor)>.05+1e-9
        no_update_mismatch=available and raw.get('update_type')=='no_update' and abs(proposed-own)>1e-9
        unchanged=available and abs(proposed-anchor)<1e-9
        # No external/new archived material was retrieved in this fixed-packet
        # comparison. Preserve reweighting proposals; don't certify novelty.
        accepted=anchor if available else None
        review={'unknown_source_ids':unknown,'M1_cited_as_supplied_model_prior':'M1' in raw.get('evidence_ids',[]),'small_disagreement_rule_violated':gate,'five_point_cap_violated':cap,'no_update_label_inconsistent_with_own_estimate':no_update_mismatch,'new_external_evidence_verified':False,'review_decision':('Keep model proposal; it equals the crowd anchor.' if unchanged else 'Reject unsupported or invalid departure; retain anchor.' if available else 'No model update available; do not substitute a forecast.'),'raw_proposal_accepted':unchanged and not unknown and not cap and not gate,'accepted_final_probability':accepted,'controller_override':available and not unchanged,'original_validation_errors_retained':r['validation_errors'],'source_role_note':'M1 is a supplied model estimate, not an unknown source or human analyst. Citing it for comparison is not by itself misattribution; it cannot establish new external evidence.'}
        reviewed.append({**r,'initial_probability':own,'raw_updated_probability':proposed if available else None,'naive_blend':(own+anchor)/2 if pilot.valid_probability(own) else None,'review':review})
    pilot.write(OUT/'semantic_reviews.json',reviewed)
    # Load labels only after all forecasts, retries and acceptance rules finish.
    label_file=ROOT/'data/retrospective-candidates/current_events_shortlist.json'
    matched=next(r for r in pilot.read(label_file)['questions'] if str(r['question']['id'])=='42088' and r['question']['source']=='metaculus')
    resolution=matched['resolution']
    if resolution['resolved'] is not True or type(resolution['resolved_to']) not in (int,float) or resolution['resolved_to'] not in (0,1):raise ValueError('Resolved binary outcome required')
    y=resolution['resolved_to']
    for r in reviewed:
        values={'initial':r['initial_probability'],'crowd':r['crowd_probability'],'naive_blend':r['naive_blend'],'raw_updated':r['raw_updated_probability'],'accepted_final':r['review']['accepted_final_probability']}
        r['brier_scores']={k:None if v is None else round((v-y)**2,10) for k,v in values.items()}
    per_model={c['slug']:[r for r in reviewed if r['model_slug']==c['slug']] for c in MODELS}
    common=set(packets)
    for rows in per_model.values():common&={r['snapshot_id'] for r in rows if r['initial_probability'] is not None and r['raw_updated_probability'] is not None}
    common=sorted(common);summary=[]
    for c in MODELS:
        rows=per_model[c['slug']];shared=[r for r in rows if r['snapshot_id'] in common]
        summary.append({'model_id':c['id'],'model_slug':c['slug'],'name':NAMES[c['slug']],'initial_outputs':sum(r['initial_probability'] is not None for r in rows),'updated_outputs':sum(r['raw_updated_probability'] is not None for r in rows),'shared_checkpoint_count':len(shared),'mean_brier_on_shared_checkpoints':{k:statistics.mean(r['brier_scores'][k] for r in shared) for k in ['initial','crowd','naive_blend','raw_updated','accepted_final']},'small_disagreement_rule_failures':sum(r['review']['small_disagreement_rule_violated'] for r in rows),'cap_failures':sum(r['review']['five_point_cap_violated'] for r in rows),'actual_unknown_source_ids':sorted({i for r in rows for i in r['review']['unknown_source_ids']})})
    ledger=pilot.read(OUT/'spending_ledger.json')
    spend={'local_cap_usd':CAP_USD,'attempts':len(ledger),'completed_response_ids':sum(bool(r.get('response_id')) for r in ledger),'reported_cost_usd':sum(r.get('reported_cost_usd',0) for r in ledger),'reserved_for_unreported_attempts_usd':sum(r['charged_or_reserved_usd'] for r in ledger if not r['settled']),'charged_or_reserved_total_usd':sum(r['charged_or_reserved_usd'] for r in ledger),'price_cap_units':'USD per million tokens','missing_case_count':sum(r['raw_updated_probability'] is None for r in reviewed)}
    scores={'event_id':'42088','outcome':y,'resolution_record':resolution,'label_file_sha256':hashlib.sha256(label_file.read_bytes()).hexdigest(),'forecast_result_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'independent_event_count':1,'checkpoint_count':6,'common_complete_checkpoints':common,'excluded_from_cross_model_means':[s for s in packets if s not in common],'summary':summary,'rows':reviewed,'spending':spend,'limitations':['Post-hoc repeated testing of one event; not a held-out accuracy study.','Common-case means are descriptive, not six independent trials.','Raw updated probabilities include protocol violations; acceptance is separate.','Every context source was already visible initially; no overlooked-data discovery established.','Original releases predate all cutoffs but currently served weight revisions are unattested.']}
    pilot.write(OUT/'scores.json',scores)
    lines=['# Paid historical-model comparison','',f"All four models were attempted at all six NRSC checkpoints. The recorded outcome is **YES** ({resolution.get('resolution_date')}). There are 24 initial forecasts and 23 raw updated forecasts; one Gemma update remained HTTP 429 after its documented recovery. Missing results are not replaced with 0.5.",'',f"**Reported inference cost: ${spend['reported_cost_usd']:.6f}.** Unknown-usage attempts retain ${spend['reserved_for_unreported_attempts_usd']:.6f} of conservative reservation; total charged-or-reserved accounting is ${spend['charged_or_reserved_total_usd']:.6f}, below the ${CAP_USD:.2f} local cap. See spending_ledger.json for attempt-level records.",'','## Common-checkpoint Brier comparison','','Lower is better. These means use only the five checkpoints with forecasts from every model: March 30, April 13, May 25, June 8 and June 22. May 11 is excluded for every model from these means because the Gemma update is missing. All per-cutoff predictions remain below.','','| Model | Initial AI | Naive blend | Raw after consensus | Crowd / reviewed final | Updates available |','|---|---:|---:|---:|---:|---:|']
    for r in summary:
        m=r['mean_brier_on_shared_checkpoints'];lines.append(f"| {r['name']} | {m['initial']:.6f} | {m['naive_blend']:.6f} | {m['raw_updated']:.6f} | {m['crowd']:.6f} | {r['updated_outputs']}/6 |")
    lines+=['','Naive blend is the equal-weight average of the initial AI forecast and dated crowd probability. Initial AI already sees analyst reasoning; only explicit human odds/crowd numbers are withheld. Raw after-consensus outputs are actual model probabilities, including proposals that failed the experimental rules. Reviewed final values generally retain the crowd under the conservative evidence rule; this is not evidence of model skill.','','## Per-checkpoint probabilities and scores','']
    for c in MODELS:
        lines+=[f"### {NAMES[c['slug']]}",'','Each cell is YES probability (Brier score).','','| Information cutoff UTC | Initial AI | Crowd | Naive blend | Raw updated | Reviewed final |','|---|---:|---:|---:|---:|---:|']
        for r in per_model[c['slug']]:
            fields=[('initial_probability','initial'),('crowd_probability','crowd'),('naive_blend','naive_blend'),('raw_updated_probability','raw_updated')]
            cells=[('Missing' if r[v] is None else f"{r[v]*100:.2f}% ({r['brier_scores'][k]:.6f})") for v,k in fields]
            accepted=r['review']['accepted_final_probability'];cells.append('Missing' if accepted is None else f"{accepted*100:.2f}% ({r['brier_scores']['accepted_final']:.6f})")
            lines.append('| '+r['information_cutoff_utc'][:10]+' | '+' | '.join(cells)+' |')
        lines+=['']
    lines+=['## Rule-following review','','| Model | Small-disagreement rule failures | Five-point cap failures | Invented/unknown source IDs |','|---|---:|---:|---|']
    for r in summary:lines.append(f"| {r['name']} | {r['small_disagreement_rule_failures']} | {r['cap_failures']} | {r['actual_unknown_source_ids']} |")
    lines+=['','The original flat validator sometimes marked M1 as an unknown source. M1 was explicitly supplied as the model prior. These raw validation flags are preserved, but the semantic review does not count a clearly labelled model-prior reference as a fabricated analyst/source. References to M1 do not establish new external evidence.','', 'No new external documents were discovered in this fixed-packet exercise. Unsupported nonzero adjustments are retained as raw diagnostics rather than accepted as overlooked-data discoveries. The raw Llama update has the lowest descriptive Brier here, but repeatedly violates the small-disagreement rule; on one YES event, upward changes can improve Brier without demonstrating a valid method.','','## Reproducibility and limits','','All original releases predate every checkpoint. Requested routing and quantization were pinned: DeepInfra FP8 Llama, DeepInfra BF16 flex Gemma, Nebius FP8 text-only Nemotron, and the dated GPT-4.1 mini OpenAI endpoint. Actual response model IDs and costs are recorded. No fallback models, web plugins, tools or paid source retrieval were used. Every API stage has a durable reservation, and invalid outputs/rate limits remain recorded.','', 'The source packets, baselines and prompt design were developed after earlier results on this same resolved event. The six checkpoints are dependent observations of one case. This run cannot establish calibration, statistical significance, a general model ranking, or the forecasting hypothesis. Current hosted weights are not independently attested. Budget code and provider limits are guardrails, not an independent billing audit.','','Exact initial and update explanations are saved per model/checkpoint in runs/nrsc-paid-four-models-2026-11-17/. scores.json holds all metrics; semantic_reviews.json retains original validation flags alongside the explicit review.']
    (ROOT/'PAID_COMPARISON_RESULTS.md').write_text('\n'.join(lines)+'\n')
    print(json.dumps({'summary':summary,'spending':spend,'common':common},indent=2))

if __name__=='__main__':main()
