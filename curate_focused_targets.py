"""Apply explicit, content-bound editorial decisions; never invent model reasoning.

Only pre-reviewed decisions are applied. Raw Qwen responses and probabilities remain
auditable. No outcomes are loaded or used to choose a forecast probability.
"""
import json
from pathlib import Path
from audit_lifecycle_release import digest,frozen_input,initial_input,consensus_agent_input,verify_teacher,verify_constructed_baseline

ROOT=Path(__file__).resolve().parent;DATA=ROOT/'training_data/lifecycle_v3'
def read(name):return json.loads((DATA/name).read_text())
def write(name,value):(DATA/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n')
def proposal_outputs(teacher,baseline):
 return teacher.get('raw_model_outputs') or dict(initial=teacher['initial_estimate'],baseline=baseline.get('raw_model_output',baseline['output']),corrected=teacher['corrected_estimate'])
def check_binding(decision,packet,raw,provenance):
 if decision['status']!='approved' or decision['input_sha256']!=digest(frozen_input(packet)) or decision['raw_model_outputs_sha256']!=digest(raw) or decision['model_provenance_sha256']!=digest(provenance):raise ValueError('Curator decision is stale or not approved')
 if decision['initial']['probability']!=raw['initial']['probability'] or decision['baseline']['probability']!=raw['baseline']['probability']:raise ValueError('Curator must preserve generated initial/baseline probabilities')
 if decision['correction_action'] not in ['retain_baseline','accept_model_adjustment']:raise ValueError('Unknown correction action')
 expected=raw['baseline']['probability'] if decision['correction_action']=='retain_baseline' else raw['corrected']['probability']
 if decision['corrected']['probability']!=expected:raise ValueError('Unsupported curator probability change')
def verify_generation_trace(teacher,raw):
 if set(teacher.get('generation_records',{}))!={'initial','baseline','corrected'}:raise ValueError('Three generation traces are required')
 for stage,path in teacher['generation_records'].items():
  record=json.loads((ROOT/path).read_text())
  if record.get('status')!='ok' or record.get('output')!=raw[stage]:raise ValueError('Generation trace does not match raw candidate')
  attempt=record['attempts'][-1]
  if digest(attempt['request'])!=attempt['request_sha256'] or json.loads(attempt['content'])!=raw[stage]:raise ValueError('Generation request/response binding failed')
  if attempt.get('actual_model')!=teacher['model_provenance']['model_id'] or attempt['request']['model']!=teacher['model_provenance']['model_id']:raise ValueError('Generation model identity changed')
def main():
 packets={r['checkpoint_id']:r for r in [json.loads(s) for s in (DATA/'checkpoint_packets_REVIEW_ONLY.jsonl').read_text().splitlines()]}
 eligible={r['checkpoint_id'] for r in read('teacher_eligible_checkpoints_DO_NOT_PROMPT.json')}
 baselines={r['checkpoint_id']:r for r in read('constructed_baseline_reviews_DO_NOT_PROMPT.json')};teachers={r['checkpoint_id']:r for r in read('lifecycle_teacher_reviews_DO_NOT_PROMPT.json')}
 for d in read('target_curation_decisions_DO_NOT_PROMPT.json'):
  cp=d['checkpoint_id']
  if cp not in eligible:raise ValueError('Curator decision is outside approved evidence scope')
  p=packets[cp];t=teachers[cp];b=baselines[cp];raw=proposal_outputs(t,b)
  check_binding(d,p,raw,t['model_provenance']);verify_generation_trace(t,raw)
  b.update(raw_model_output=raw['baseline'],output=d['baseline'],target_origin='Qwen probability with AI-curated source evidence notes',rationale_origin='AI-assisted editorial evidence summary, not original/private model reasoning',review_status='semantically_reviewed')
  b['semantic_review']=dict(status='approved',output_sha256=digest(b['output']),reviewer=d['reviewer'],rationale=d['review_rationale'])
  t.update(raw_model_outputs=raw,initial_estimate=d['initial'],corrected_estimate=d['corrected'],target_origin='Qwen proposals with explicit AI-assisted evidence curation and baseline-retention guard',rationale_origin='AI-assisted editorial evidence summary, not original/private model reasoning',curation=dict(decision_sha256=digest(d),raw_model_outputs_sha256=digest(raw),correction_action=d['correction_action'],probability_changed_by_guard=raw['corrected']['probability']!=d['corrected']['probability']),review_status='semantically_reviewed')
  t['correction_input']=dict(evidence=frozen_input(p),independent_ai_estimate=raw['initial'],source_based_baseline=raw['baseline'])
  t['correction_input_sha256']=digest(t['correction_input'])
  t['semantic_review']=dict(status='approved',target_sha256=digest(dict(initial_estimate=t['initial_estimate'],corrected_estimate=t['corrected_estimate'])),reviewer=d['reviewer'],rationale=d['review_rationale'])
  errors=verify_constructed_baseline(b,p)+verify_teacher(t,p)
  if errors:raise ValueError('Curated target failed release checks: '+','.join(errors))
 write('constructed_baseline_reviews_DO_NOT_PROMPT.json',list(baselines.values()));write('lifecycle_teacher_reviews_DO_NOT_PROMPT.json',list(teachers.values()))
 print('Applied bound curator decisions:',len(read('target_curation_decisions_DO_NOT_PROMPT.json')))
if __name__=='__main__':main()
