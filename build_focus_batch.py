"""Publish a small, evidence-reviewed working batch without deleting shelved research."""
import json
from pathlib import Path
from audit_lifecycle_release import digest,frozen_input

ROOT=Path(__file__).resolve().parent;BASE=ROOT/'training_data/lifecycle_v3';OUT=BASE/'focus_batch'
def read(name):return json.loads((BASE/name).read_text())
def rows(name):return [json.loads(s) for s in (BASE/name).read_text().splitlines() if s.strip()]
def write(name,value):(OUT/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
def jsonl(name,value):(OUT/name).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in value))

def main():
 manifest=read('FOCUS_BATCH_DO_NOT_PROMPT.json');keys=set(manifest['selected_event_keys']);OUT.mkdir(exist_ok=True)
 questions=[q for q in rows('active_questions_REVIEW_ONLY.jsonl') if q['event_key'] in keys]
 histories=[h for h in rows('event_histories_DO_NOT_PROMPT.jsonl') if h['event_key'] in keys]
 packets=[p for p in rows('checkpoint_packets_REVIEW_ONLY.jsonl') if p['event_key'] in keys]
 events={r['event_key']:r for r in read('release_event_audit_DO_NOT_PROMPT.json')}
 checkpoints={r['checkpoint_id']:r for r in read('release_checkpoint_audit_DO_NOT_PROMPT.json')}
 labels={r['event_key']:r for r in read('release_label_integrity_DO_NOT_PROMPT.json')}
 eligible=[p for p in packets if checkpoints[p['checkpoint_id']]['research_ready']]
 approved=[r for r in rows('approved_training_export.jsonl') if r['event_key'] in keys]
 summaries=[];details=['# Focused event details and evidence reviews — DO NOT PROMPT','',
 'These notes include outcomes and retrospective coverage checks. Use only the separately exported checkpoint inputs for model generation. Reviews are AI-assisted, not independent human certification.','']
 for h in histories:
  key=h['event_key'];question=next(q for q in questions if q['event_key']==key);ev=events[key];lab=labels.get(key,{})
  label_ready=bool(lab.get('checks_pass')) and lab.get('label_record_sha256')==digest(h['terminal_resolution_audit']) and not any(r.startswith('label_') for r in ev['blocking_reasons'])
  evidence_ready=ev['full_duration_review_approved'] and any(p['event_key']==key for p in eligible)
  summaries.append(dict(event_key=key,question=h['question'],label_verified=label_ready,evidence_review_complete=evidence_ready,evidence_ready_checkpoints=sum(p['event_key']==key for p in eligible),training_ready=ev['training_ready']))
  details+=['## '+h['question'],'',f"Event ID: `{key}`. Forecasting period begins {h['history_start_proposal_utc']}; forecast inputs stop at {h['forecast_exclusion_at_or_after_utc']}.",'',
   '### Resolution criteria','',question['resolution_criteria'],'','### Verified outcome — audit only','',f"**Label: {'Yes (1)' if h['terminal_resolution_audit']['adjudicated_label']==1 else 'No (0)'}**",'',h['terminal_resolution_audit']['reason'],
   '','Source: '+h['terminal_resolution_audit']['source_url'],'','### Evidence and attributed reasoning','']
  for s in h['reviewed_evidence_timeline']:
   text=s.get('published_argument') or s.get('summary') or s.get('published_reasons')
   if not isinstance(text,str):text=json.dumps(text,ensure_ascii=False)
   details+=[f"- **{s['kind']}**, available by archived capture `{s['capture_timestamp']}`: {text} [Source]({s['archive_url']})"]
   if s.get('kind')!='fact' and s.get('published_reasons'):details+=['  Reasons: '+'; '.join(s['published_reasons'])]
   limits=s.get('limits') or s.get('limitations') or s.get('counterarguments_and_limits')
   if limits:details+=['  Limits: '+(limits if isinstance(limits,str) else '; '.join(limits))]
  details+=['','### Checkpoint review','', '| Cutoff (UTC) | Facts | Expert views | Public/stakeholder views | Evidence approved |','|---|---:|---:|---:|---|']
  for p in packets:
   if p['event_key']==key:details.append(f"| {p['information_cutoff_utc']} | {len(p['reviewed_factual_notes'])} | {len(p['expert_opinions'])} | {len(p['public_or_stakeholder_opinions'])} | {checkpoints[p['checkpoint_id']]['research_ready']} |")
  event_targets=[r for r in approved if r['event_key']==key]
  if event_targets:
   details+=['','### Synthetic training demonstrations — not historical crowd forecasts','', 'Probabilities are Qwen proposals and explicitly curated guard demonstrations. Edited source notes are not claimed original/private model reasoning. The verified outcome is separate probability supervision; these model probabilities are not ground truth.','', '| Checkpoint | Initial AI | Source-synthesized baseline | Curated correction |','|---|---:|---:|---:|']
   for r in event_targets:details.append(f"| {r['checkpoint_id'].split('@life-')[-1]} | {r['raw_model_outputs']['initial']['probability']:.2f} | {r['baseline']['probability']:.2f} | {r['corrected_target']['probability']:.2f} |")
  if 'f4e752d2' in key:
   details+=['','The recovered forecasting period follows oral argument. The official docket contains no recorded formal entries between March 23 and June 29. This audit supports retaining dated arguments during that interval; it does not prove an absence of all news or private deliberation. That retrospective finding is excluded from the model input. June 5 excludes the June 6 CRS capture; later selected checkpoints include it. The first-day benchmark checkpoint is withheld for timezone uncertainty. Expert commentary includes a directional oral-argument impression and contrary judicial/statutory arguments, without invented numerical odds.','']
  elif evidence_ready:
   details+=['','The June 19 archived announcement supplies the revised offer, strike cancellation and membership-ballot schedule. Independent Nuffield analysis supplies earlier workforce context; it is not a prediction of the ballot. March-offer advocacy is withheld from current opinion inputs after the June 19 update. The transition checkpoint on June 13 remains excluded because its contemporaneous coverage is insufficient. Current June-offer commentary is government/NHS advocacy; no representative public or numerical human consensus is claimed.','']
  else:
   details+=['','**Coverage incomplete:** June 11 strike threats cannot serve as current information after the June 12–13 revised offer and cancellation. Those developments and the membership ballot need verified pre-checkpoint captures. Independent analyst reasoning is also missing. The June 29 acceptance records verify the label only. Earlier collection encountered 503/429 errors. A guarded standard-replay fallback subsequently recovered one additional source, pending body review; other capture failures remain. A UK government archive probe redirected to a November capture, which was rejected for forecasting use. See ../archive_transport_diagnosis_DO_NOT_PROMPT.json for the access diagnosis.','']
 accounting=read('STATUS.json');ready_events=sum(r['training_ready'] for r in summaries)
 stage='training_ready_pilot' if ready_events==len(keys) else 'targets_pending_review' if all(r['evidence_review_complete'] for r in summaries) else 'evidence_review_in_progress'
 summary=dict(selected_events=len(keys),shelved_events=len(manifest['deferred_events']),verified_labels=sum(r['label_verified'] for r in summaries),evidence_review_complete_events=sum(r['evidence_review_complete'] for r in summaries),evidence_ready_checkpoints=len(eligible),training_ready_events=ready_events,approved_training_records=len(approved),status=stage,events=summaries,teacher_model_calls=accounting.get('model_calls',0),inference_spend_usd=accounting.get('inference_spend_usd',0),total_budget_committed_usd=accounting.get('total_budget_committed_usd',0),spending_cap_usd=5.0,observed_crowd_control_available=False,serving_weights_independently_attested=False)
 summary.update(training_ready=ready_events==len(keys),last_review_singapore='2026-11-20',baseline_retention_examples=sum(r['corrected_target']['probability']==r['baseline']['probability'] for r in approved),residual_adjustment_examples=sum(r['corrected_target']['probability']!=r['baseline']['probability'] for r in approved),initial_to_final_changed_examples=sum(r['raw_model_outputs']['initial']['probability']!=r['corrected_target']['probability'] for r in approved),curator_guard_rejected_adjustments=sum(bool((r.get('curation') or {}).get('probability_changed_by_guard')) for r in approved))
 summary['split_checkpoint_counts']={s:sum(r['split']==s for r in approved) for s in ['train','development','test']}
 summary['split_event_counts']={s:len({r['event_key'] for r in approved if r['split']==s}) for s in ['train','development','test']}
 write('STATUS.json',summary);jsonl('questions_REVIEW_ONLY.jsonl',questions);jsonl('checkpoint_packets_REVIEW_ONLY.jsonl',packets)
 jsonl('evidence_ready_checkpoint_inputs.jsonl',[dict(checkpoint_id=p['checkpoint_id'],input_sha256=digest(frozen_input(p)),input=frozen_input(p)) for p in eligible])
 write('outcomes_DO_NOT_PROMPT.json',[h['terminal_resolution_audit'] for h in histories]);jsonl('approved_training_export.jsonl',approved)
 (OUT/'EVENT_DETAILS_DO_NOT_PROMPT.md').write_text('\n'.join(details).rstrip()+'\n')
 lines=['# Focused training-data pilot','',
  f"Working on **{len(keys)} events**; **{len(manifest['deferred_events'])} other research events are shelved**, with their source material preserved. The 100-event expansion goal is deferred while this batch is completed.",'',
  '| Event | Label verified | Evidence review complete | Approved evidence checkpoints |','|---|---|---|---:|']
 for r in summaries:lines.append(f"| {r['question']} | {r['label_verified']} | {r['evidence_review_complete']} | {r['evidence_ready_checkpoints']} |")
 lines+=['',
  'Read [event details, dated sources and analysis](EVENT_DETAILS_DO_NOT_PROMPT.md). Outcomes and retrospective audit information are isolated there and in `outcomes_DO_NOT_PROMPT.json`.',
  '', f"Training-ready pilot events: **{ready_events}**; approved records: **{len(approved)}**. Use `approved_training_export.jsonl`, not the full research checkpoint file. Evidence-only inputs remain in `evidence_ready_checkpoint_inputs.jsonl`.",
  '', 'Each approved record separates `initial_input`, `baseline_input`, and `correction_input`. The blinded initial input excludes opinions, article URLs and curator comments that could reveal analyst stance or later developments. `target_outcome` is the verified binary supervision label and never appears inside a model input. Train probability calibration against that label; initial/baseline probabilities are diagnostic model outputs, not probability ground truth.',
  '', 'Raw Qwen proposals and generation traces are retained. Edited explanations are explicitly AI-curator evidence summaries, not original/private model reasoning. `correction_input` preserves the actual raw model proposals used in generation; curated targets can therefore teach source-attribution repairs. One unsupported raw adjustment was rejected under the baseline-retention guard. The curated correction demonstrations all retain the baseline: this pilot supports source citation, integration and abstention tests, but has no approved residual-adjustment examples for a balanced adjustment curriculum.',
  '', f"The durable ledger records {summary['teacher_model_calls']} API attempts, ${summary['inference_spend_usd']:.6f} in reported generation charges, and ${summary['total_budget_committed_usd']:.6f} charged/reserved including the earlier tracked experiment, against the $5 cap. Qwen3.5-9B is pinned to the named public model and provider policy; routed weight bytes are not independently attested. Its pre-checkpoint knowledge bound is conditional on that identity mapping.",
  '', 'No approved exact-target observed crowd-probability control is available. The baseline is explicitly an AI synthesis of published qualitative views. Two events cannot establish forecast accuracy or support a meaningful train/development/test comparison; the 100-event benchmark release remains unapproved.',
  '', f"Preserved family assignments: {summary['split_checkpoint_counts']['train']} train and {summary['split_checkpoint_counts']['development']} development records, each split containing one event family; no test family. These assignments are for the eventual expanded corpus, not evidence that two events suffice to train or evaluate a useful forecasting model.",
  '', 'Selection used source availability and question clarity before any new model predictions or scores. This convenient pilot is not a representative benchmark sample.',
  '', 'Rebuild with `python build_lifecycle_dataset.py`, `work/btf3-venv/bin/python audit_lifecycle_labels.py`, then `python audit_lifecycle_release.py`. Release auditing refreshes this folder. Collection defaults to the focused IDs and stops on archive rate limits; `--retry-transient` retries failed requests only after cooldown.']
 (OUT/'README.md').write_text('\n'.join(lines)+'\n')
 registry_path=ROOT/'training_data/ACTIVE_CORPUS.json';registry=json.loads(registry_path.read_text())
 registry['status']='LIFECYCLE_V3_TRAINING_READY_PILOT' if ready_events==len(keys) else 'LIFECYCLE_V3_FOCUSED_EVIDENCE_COMPLETION';registry['research_inventory']=dict(directory='lifecycle_v3',events=len(rows('active_questions_REVIEW_ONLY.jsonl')),shelved_events=len(manifest['deferred_events']),focus_manifest='lifecycle_v3/FOCUS_BATCH_DO_NOT_PROMPT.json')
 registry['active_dataset']=dict(directory='lifecycle_v3/focus_batch',active_questions='lifecycle_v3/focus_batch/questions_REVIEW_ONLY.jsonl',input_candidate_file='lifecycle_v3/focus_batch/checkpoint_packets_REVIEW_ONLY.jsonl',evidence_ready_inputs='lifecycle_v3/focus_batch/evidence_ready_checkpoint_inputs.jsonl',approved_export='lifecycle_v3/focus_batch/approved_training_export.jsonl',status_file='lifecycle_v3/focus_batch/STATUS.json',readiness_report='lifecycle_v3/focus_batch/README.md',active_events=len(keys),checkpoint_candidates=len(packets),approved_training_records=len(approved))
 registry_path.write_text(json.dumps(registry,indent=2)+'\n')
 status=read('STATUS.json');status.update(focus_events=len(keys),shelved_research_events=len(manifest['deferred_events']));(BASE/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
 if (ROOT/'training_data/NUMERIC_BASELINE_POLICY.json').exists():
  from select_numeric_baseline_events import main as select_numeric_baselines
  select_numeric_baselines()
 print('Focused evidence batch:',json.dumps(summary));return summary

if __name__=='__main__':main()
