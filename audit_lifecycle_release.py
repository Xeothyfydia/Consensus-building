"""Evidence-bound release gates; no network/model calls and no outcome values in prompts.

Presence counts are screening aids. Explicit content-bound curator reviews are still
required for scope, duration and cutoff safety. Missing reviews never become approvals.
"""
import collections,datetime as dt,hashlib,json,math
from pathlib import Path
from build_lifecycle_dataset import time,capture
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/lifecycle_v3'
MIN_RELEASE_EVENTS=100
REVIEW_SECTIONS=('question_scope','full_duration_narrative','cutoff_safety')
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def load(name,default):
 p=OUT/name;return json.loads(p.read_text()) if p.exists() else default
def rows(name):return [json.loads(s) for s in (OUT/name).read_text().splitlines() if s.strip()]
def frozen_input(p):return {k:p[k] for k in ['event_key','question','resolution_criteria','information_cutoff_utc','reviewed_factual_notes','expert_opinions','public_or_stakeholder_opinions']}
def initial_input(p):
 # Article slugs can reveal analyst predictions even when opinion text is hidden.
 result={k:p[k] for k in ['question','resolution_criteria','information_cutoff_utc']}
 result['reviewed_factual_notes']=[{k:s[k] for k in ['source_id','summary','capture_timestamp'] if k in s} for s in p['reviewed_factual_notes']]
 return result
def consensus_agent_input(p):return {k:p[k] for k in ['question','resolution_criteria','information_cutoff_utc','reviewed_factual_notes','expert_opinions','public_or_stakeholder_opinions']}
def event_fingerprint(h,question):
 return digest(dict(question=question['question'],criteria=question['resolution_criteria'],start=h['history_start_proposal_utc'],forecast_anchor=h.get('forecast_start_anchor_sha256'),boundary=h['forecast_exclusion_at_or_after_utc'],sources=sorted({r['payload_sha256'] for r in h['reviewed_evidence_timeline']}),reviewed_source_notes_sha256=digest(h['reviewed_evidence_timeline']),terminal_audit=h['terminal_resolution_audit'],onset_proof=h.get('onset_proof_sha256'),coverage_audits=h.get('coverage_audit_documents',[])))
def verify_review(review,fingerprint,known_ids):
 if not isinstance(review,dict) or review.get('event_fingerprint')!=fingerprint:return False
 if not review.get('reviewer') or len(review.get('rationale','').strip())<30:return False
 if not set(review.get('supporting_source_ids',[])) or not set(review['supporting_source_ids'])<=known_ids:return False
 return review.get('status')=='approved'
def probability(value):return not isinstance(value,bool) and isinstance(value,(int,float)) and math.isfinite(value) and 0<=value<=1
def generation_accounting():
 path=ROOT/'runs/focused-qwen-2026-11-20/spending_ledger.json'
 ledger=json.loads(path.read_text()) if path.exists() else [];attempts=[r for r in ledger if r.get('kind')=='model_attempt']
 return dict(model_calls=len(attempts),inference_spend_usd=sum(r.get('reported_cost_usd',0) for r in attempts),inference_charged_or_reserved_usd=sum(r['charged_or_reserved_usd'] for r in attempts),total_budget_committed_usd=sum(r['charged_or_reserved_usd'] for r in ledger),spending_cap_usd=5.0)
def verify_teacher(t,packet):
 errors=[];initial=t.get('initial_estimate',{});corrected=t.get('corrected_estimate',{})
 if t.get('raw_model_outputs'):
  raw=t['raw_model_outputs'];curation=t.get('curation',{})
  if curation.get('raw_model_outputs_sha256')!=digest(raw):errors.append('raw_model_proposals_changed')
  if initial.get('probability')!=raw['initial'].get('probability') or t.get('consensus_probability')!=raw['baseline'].get('probability'):errors.append('curator_changed_initial_or_baseline_probability')
  actual=t.get('correction_input',{})
  if t.get('correction_input_sha256')!=digest(actual) or actual!=dict(evidence=frozen_input(packet),independent_ai_estimate=raw['initial'],source_based_baseline=raw['baseline']):errors.append('actual_correction_input_changed_or_unbound')
  if curation.get('correction_action')=='retain_baseline' and corrected.get('probability')!=raw['baseline'].get('probability'):errors.append('baseline_retention_guard_mismatch')
  try:
   from curate_focused_targets import verify_generation_trace
   verify_generation_trace(t,raw)
  except (OSError,ValueError,KeyError,TypeError):errors.append('model_generation_trace_changed_or_missing')
 if t.get('initial_input_sha256')!=digest(initial_input(packet)):errors.append('initial_blinded_input_unbound')
 if t.get('input_sha256')!=digest(frozen_input(packet)):errors.append('teacher_input_changed_or_unbound')
 provenance=t.get('model_provenance',{})
 try:
  if time(provenance['verified_knowledge_no_later_than_utc'])>time(packet['information_cutoff_utc']):errors.append('teacher_knowledge_after_checkpoint')
 except (KeyError,ValueError,TypeError):errors.append('teacher_knowledge_bound_missing')
 if not provenance.get('model_version') or not provenance.get('supporting_url'):errors.append('teacher_model_identity_or_provenance_missing')
 fact_ids={r['source_id'] for r in packet['reviewed_factual_notes'] if r.get('source_id')}
 all_ids=fact_ids|{r['source_id'] for r in packet['expert_opinions']+packet['public_or_stakeholder_opinions'] if r.get('source_id')}
 for name,obj,allowed in [('initial',initial,fact_ids),('corrected',corrected,all_ids)]:
  if not probability(obj.get('probability')):errors.append(name+'_invalid_probability')
  reasons=obj.get('reasons',[])
  if not reasons:errors.append(name+'_cited_reasons_missing')
  for reason in reasons:
   if not isinstance(reason,dict) or reason.get('source_id') not in allowed or not reason.get('evidence') or not reason.get('effect'):errors.append(name+'_unsupported_reason')
 if corrected.get('consensus_probability_used')!=t.get('consensus_probability',t.get('observed_consensus_probability')):errors.append('teacher_consensus_baseline_mismatch')
 if not probability(t.get('consensus_probability',t.get('observed_consensus_probability'))):errors.append('teacher_consensus_probability_missing')
 review=t.get('semantic_review',{})
 target_hash=digest(dict(initial_estimate=initial,corrected_estimate=corrected))
 if review.get('status')!='approved' or review.get('target_sha256')!=target_hash or not review.get('reviewer') or not review.get('rationale'):errors.append('teacher_semantic_review_unbound_or_missing')
 return sorted(set(errors))
def verify_constructed_baseline(r,p):
 errors=[];out=r.get('output',{});provenance=r.get('model_provenance',{})
 if r.get('input_sha256')!=digest(consensus_agent_input(p)):errors.append('constructed_baseline_input_changed_or_unbound')
 if r.get('baseline_type')!='ai_synthesized_from_published_analysis':errors.append('constructed_baseline_type_missing')
 if not probability(out.get('probability')):errors.append('constructed_baseline_invalid_probability')
 opinion_ids={x['source_id'] for x in p['expert_opinions']+p['public_or_stakeholder_opinions']}
 allowed=opinion_ids|{x['source_id'] for x in p['reviewed_factual_notes']};reasons=out.get('reasons',[])
 if len(reasons)<2:errors.append('constructed_baseline_cited_reasons_missing')
 cited={x.get('source_id') for x in reasons if isinstance(x,dict)}
 if len(cited)<2 or not cited&opinion_ids:errors.append('constructed_baseline_attributed_analysis_missing')
 for reason in reasons:
  if not isinstance(reason,dict) or reason.get('source_id') not in allowed or not reason.get('evidence') or not reason.get('effect'):errors.append('constructed_baseline_reason_unsupported')
 if out.get('is_observed_human_probability') is not False or not out.get('limitations'):errors.append('constructed_baseline_must_not_claim_observed_consensus')
 try:
  if time(provenance['verified_knowledge_no_later_than_utc'])>time(p['information_cutoff_utc']):errors.append('constructed_baseline_model_knowledge_after_checkpoint')
 except (ValueError,TypeError,KeyError):errors.append('constructed_baseline_model_knowledge_missing')
 if not provenance.get('model_version') or not provenance.get('supporting_url'):errors.append('constructed_baseline_provenance_missing')
 review=r.get('semantic_review',{})
 if review.get('status')!='approved' or review.get('output_sha256')!=digest(out) or not review.get('reviewer') or not review.get('rationale'):errors.append('constructed_baseline_semantic_review_missing_or_stale')
 return sorted(set(errors))

def main():
 histories={h['event_key']:h for h in rows('event_histories_DO_NOT_PROMPT.jsonl')};questions={q['event_key']:q for q in rows('active_questions_REVIEW_ONLY.jsonl')};packets=rows('checkpoint_packets_REVIEW_ONLY.jsonl');by=collections.defaultdict(list)
 for p in packets:by[p['event_key']].append(p)
 label_proofs={r['event_key']:r for r in load('release_label_integrity_DO_NOT_PROMPT.json',[])}
 reviews={r['event_key']:r for r in load('readiness_reviews_DO_NOT_PROMPT.json',[])}
 consensus={r['checkpoint_id']:r for r in load('consensus_verification_DO_NOT_PROMPT.json',[])}
 constructed={r['checkpoint_id']:r for r in load('constructed_baseline_reviews_DO_NOT_PROMPT.json',[])}
 teachers={r['checkpoint_id']:r for r in load('lifecycle_teacher_reviews_DO_NOT_PROMPT.json',[])}
 focus=load('FOCUS_BATCH_DO_NOT_PROMPT.json',None);focus_keys=set(focus['selected_event_keys']) if focus else None
 from lifecycle_source_integrity import inspect_source,verify_consensus
 event_reports=[];checkpoint_reports=[];approved=[];eligible=[];full_duration=0;source_checks={}
 for key,h in histories.items():
  question=questions[key];fingerprint=event_fingerprint(h,question);review=reviews.get(key,{});ids={r['source_id'] for r in h['reviewed_evidence_timeline'] if r.get('source_id')};event_errors=[]
  if focus_keys is not None and key not in focus_keys:event_errors.append('event_shelved_outside_focus_batch')
  if h['terminal_resolution_audit'].get('payload_sha256'):ids.add('outcome:'+h['terminal_resolution_audit']['payload_sha256'])
  if h.get('onset_proof_sha256'):ids.add('onset:'+h['onset_proof_sha256'])
  if h.get('forecast_start_anchor_sha256'):ids.add('forecast-anchor:'+h['forecast_start_anchor_sha256'])
  from focused_coverage_audit import verify_coverage_audit
  for doc in h.get('coverage_audit_documents',[]):
   ids.add('coverage-audit:'+doc['payload_sha256'])
   event_errors+=verify_coverage_audit(doc)
  for source in h['reviewed_evidence_timeline']:
   check=inspect_source(source);source_checks[(key,source['source_id'],source['payload_sha256'])]=dict(event_key=key,**check)
  if question['resolution_criteria'].strip().lower() in ['', 'n/a', 'none', 'unknown'] or len(question['resolution_criteria'].strip())<20:event_errors.append('resolution_criteria_missing_or_not_usable')
  if not h['source_verified_label']:event_errors.append('independent_label_missing')
  else:
   proof=label_proofs.get(key,{})
   if not proof.get('checks_pass') or proof.get('label_record_sha256')!=digest(h['terminal_resolution_audit']):event_errors.append('label_integrity_review_missing_or_stale')
   for artifact in proof.get('proof_artifacts',[]):
    try:
     if hashlib.sha256((ROOT/artifact['payload_file']).read_bytes()).hexdigest()!=artifact['payload_sha256']:event_errors.append('label_proof_bytes_changed')
    except OSError:event_errors.append('label_proof_bytes_missing')
  if not h.get('forecast_start_anchor_verified'):event_errors.append('forecast_start_anchor_missing')
  for section in REVIEW_SECTIONS:
   if not verify_review(review.get(section),fingerprint,ids):event_errors.append(section+'_review_missing_or_stale')
  duration_approved=not event_errors
  if duration_approved:full_duration+=1
  selected=set(review.get('selected_checkpoint_ids',[]));known={p['checkpoint_id'] for p in by[key]}
  if not selected or not selected<=known:event_errors.append('selected_checkpoints_missing_or_unknown')
  if len(selected)<3:event_errors.append('fewer_than_three_reviewed_checkpoints')
  candidates=[]
  for p in by[key]:
   cp=p['checkpoint_id'];errors=list(event_errors);input_hash=digest(frozen_input(p));r=consensus.get(cp,{})
   if h.get('forecast_anchor_type')=='earliest_recovered_benchmark_question_reference' and p['branch']=='btf3' and time(p['information_cutoff_utc'])<time(h['history_start_proposal_utc'])+dt.timedelta(days=1):errors.append('benchmark_timezone_uncertainty_requires_later_checkpoint')
   if cp not in selected:errors.append('checkpoint_not_selected_for_release')
   if len(p['reviewed_factual_notes'])<2:errors.append('fewer_than_two_reviewed_factual_notes')
   for source in p['reviewed_factual_notes']+p['expert_opinions']+p['public_or_stakeholder_opinions']:
    if source_checks[(key,source['source_id'],source['payload_sha256'])]['issues']:errors.append('source_integrity_or_provenance_unverified')
    if capture(source)>=time(p['information_cutoff_utc']):errors.append('source_capture_not_before_checkpoint')
   if not p['expert_opinions']:errors.append('expert_argument_missing')
   if not p['public_or_stakeholder_opinions']:errors.append('public_or_stakeholder_argument_missing')
   groups={s.get('independence_group',s.get('url')) for s in p['expert_opinions']+p['public_or_stakeholder_opinions']}
   if len(groups)<2:errors.append('fewer_than_two_argument_source_groups')
   cp_review=review.get('checkpoints',{}).get(cp,{})
   if cp_review.get('input_sha256')!=input_hash or cp_review.get('status')!='approved' or not cp_review.get('reviewer') or not cp_review.get('rationale'):errors.append('checkpoint_content_review_missing_or_stale')
   evidence_ready=not errors
   observed_errors=[]
   if not probability(r.get('probability')) or r.get('status')!='source_verified' or r.get('exact_target_match') is not True or not r.get('source_url') or not r.get('payload_sha256') or r.get('input_sha256')!=input_hash:observed_errors.append('exact_target_dated_consensus_missing')
   else:
    try:
     observed=time(r['observed_at_utc']);available=time(r['available_no_later_than_utc']);cut=time(p['information_cutoff_utc'])
     if observed>available or available>=cut:observed_errors.append('consensus_not_available_before_checkpoint')
    except (ValueError,TypeError,KeyError):observed_errors.append('consensus_date_invalid')
    observed_errors+=verify_consensus(r,p)
   observed_ready=not observed_errors;generated=constructed.get(cp,{})
   constructed_errors=verify_constructed_baseline(generated,p) if generated else ['constructed_baseline_missing']
   baseline_ready=observed_ready or not constructed_errors
   baseline=dict(baseline_type=r['consensus_type'],probability=r['probability'],source_url=r['source_url'],payload_sha256=r['payload_sha256']) if observed_ready else dict(baseline_type='ai_synthesized_from_published_analysis',probability=generated['output']['probability'],input_sha256=generated['input_sha256']) if not constructed_errors else None
   teacher=teachers.get(cp,{})
   teacher_errors=verify_teacher(teacher,p) if evidence_ready and baseline_ready else ['research_evidence_or_baseline_not_ready']
   if evidence_ready and baseline_ready and teacher.get('consensus_probability',teacher.get('observed_consensus_probability'))!=baseline['probability']:teacher_errors.append('teacher_differs_from_verified_baseline')
   ready=evidence_ready and baseline_ready and not teacher_errors
   blockers=sorted(set(errors+([] if baseline_ready else ['source_based_or_observed_baseline_missing'])+teacher_errors))
   checkpoint_reports.append(dict(event_key=key,checkpoint_id=cp,input_sha256=input_hash,research_ready=evidence_ready,baseline_ready=baseline_ready,observed_baseline_control_ready=observed_ready,training_ready=ready,blocking_reasons=blockers,observed_control_blockers=observed_errors))
   if evidence_ready:eligible.append(dict(checkpoint_id=cp,event_key=key,input_sha256=input_hash,information_cutoff_utc=p['information_cutoff_utc'],baseline_generation_eligible=True,observed_baseline_control_ready=observed_ready))
   if ready:
    baseline_output=generated['output'] if not constructed_errors else dict(probability=baseline['probability'],is_observed_human_probability=True,source_url=baseline['source_url'])
    candidates.append(dict(event_key=key,checkpoint_id=cp,correlation_family=question['correlation_family'],input=frozen_input(p),initial_input=initial_input(p),baseline_input=consensus_agent_input(p),correction_input=teacher.get('correction_input',dict(evidence=frozen_input(p),independent_ai_estimate=teacher['initial_estimate'],source_based_baseline=baseline_output)),target_outcome=h['terminal_resolution_audit']['adjudicated_label'],baseline=baseline,baseline_target=baseline_output,initial_target=teacher['initial_estimate'],corrected_target=teacher['corrected_estimate'],raw_model_outputs=teacher.get('raw_model_outputs'),curation=teacher.get('curation'),target_origin=teacher.get('target_origin','Unedited model generation'),rationale_origin=teacher.get('rationale_origin','Model-generated explanation'),generation_records=teacher.get('generation_records'),supervision_policy='Verified target_outcome is probability supervision. Synthetic probabilities are diagnostic/model features, not probability ground truth. Curated text is an editorial evidence-summary/guard demonstration, not original private model reasoning.',model_provenance=teacher['model_provenance']))
  event_ready=not event_errors and len(candidates)>=3 and len(candidates)==len(selected)
  if event_ready:approved+=candidates
  event_reports.append(dict(event_key=key,event_fingerprint=fingerprint,source_label_verified=h['source_verified_label'],onset_anchored=h['event_onset_verified'],full_duration_review_approved=duration_approved,training_ready=event_ready,approved_checkpoint_candidates=len(candidates),blocking_reasons=sorted(set(event_errors+([] if event_ready else ['event_training_targets_incomplete'])))))
 # Family assignments are deterministic and label-blind; no family crosses splits.
 for r in approved:
  bucket=int(hashlib.sha256(r['correlation_family'].encode()).hexdigest()[:8],16)%10;r['split']='train' if bucket<7 else 'development' if bucket<9 else 'test'
 event_count=sum(r['training_ready'] for r in event_reports)
 summary=dict(active_events=len(histories),required_release_events=MIN_RELEASE_EVENTS,primary_experiment='two_agent_with_explicitly_AI_synthesized_source_based_baseline_or_verified_observed_baseline',observed_baseline_control_checkpoints=sum(r['observed_baseline_control_ready'] for r in checkpoint_reports),source_verified_label_events=sum(h['source_verified_label'] for h in histories.values()),onset_anchored_events=sum(h['event_onset_verified'] for h in histories.values()),full_duration_reviews_approved=full_duration,research_ready_checkpoints=len(eligible),training_ready_events=event_count,training_ready_checkpoints=len(approved),release_ready=event_count>=MIN_RELEASE_EVENTS and all(any(r['split']==s for r in approved) for s in ['train','development','test']),auditor_performs_no_model_calls=True,teacher_generation_model_calls=generation_accounting()["model_calls"],blocker_checkpoint_counts=dict(collections.Counter(x for r in checkpoint_reports for x in r['blocking_reasons'])))
 for name,value in [('RELEASE_READINESS.json',summary),('release_source_integrity_DO_NOT_PROMPT.json',list(source_checks.values())),('release_event_audit_DO_NOT_PROMPT.json',event_reports),('release_checkpoint_audit_DO_NOT_PROMPT.json',checkpoint_reports),('teacher_eligible_checkpoints_DO_NOT_PROMPT.json',eligible)]: (OUT/name).write_text(json.dumps(value,indent=2)+'\n')
 (OUT/'approved_training_export.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in approved))
 cp_audits={r['checkpoint_id']:r for r in checkpoint_reports};event_audits={r['event_key']:r for r in event_reports}
 for p in packets:
  audit=cp_audits[p['checkpoint_id']];p.update(training_ready=event_audits[p['event_key']]['training_ready'] and audit['training_ready'],teacher_generation_eligible=audit['research_ready'],blocking_reasons=audit['blocking_reasons'])
 (OUT/'checkpoint_packets_REVIEW_ONLY.jsonl').write_text(''.join(json.dumps(p,ensure_ascii=False)+'\n' for p in packets))
 for name in ['active_questions_REVIEW_ONLY.jsonl','verified_label_core_REVIEW_ONLY.jsonl']:
  events=rows(name)
  for q in events:q['training_ready']=event_audits[q['event_key']]['training_ready']
  (OUT/name).write_text(''.join(json.dumps(q,ensure_ascii=False)+'\n' for q in events))
 status=load('STATUS.json',{});status.update(training_ready=summary['release_ready'],approved_training_records=len(approved),training_ready_events=event_count,research_ready_checkpoints=len(eligible),events_with_certified_full_duration_coverage=full_duration)
 status.update(generation_accounting())
 status['pilot_training_ready']=bool(focus and event_count==len(focus_keys))
 status['training_ready_scope']='The training_ready flag governs the 100-event benchmark release; focused-pilot readiness is reported separately.'
 (OUT/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
 for h in histories.values():
  h['full_event_duration_covered']=event_audits[h['event_key']]['full_duration_review_approved']
  h['coverage_certification_scope']='Substantive AI-assisted review of the recovered forecasting period and earlier background; not a claim of exhaustive sources.'
 (OUT/'event_histories_DO_NOT_PROMPT.jsonl').write_text(''.join(json.dumps(h,ensure_ascii=False)+'\n' for h in histories.values()))
 registry_path=ROOT/'training_data/ACTIVE_CORPUS.json';registry=json.loads(registry_path.read_text());registry['active_dataset']['approved_training_records']=len(approved);registry_path.write_text(json.dumps(registry,indent=2)+'\n')
 if focus:
  from build_focus_batch import main as build_focus
  build_focus()
 if (ROOT/'training_data/NUMERIC_BASELINE_POLICY.json').exists():
  from select_numeric_baseline_events import main as select_numeric_baselines
  select_numeric_baselines()
 print(json.dumps(summary,indent=2));return summary
if __name__=='__main__':main()
