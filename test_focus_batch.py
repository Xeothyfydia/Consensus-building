import copy,json,unittest
from pathlib import Path
from audit_lifecycle_release import digest,frozen_input
from collect_lifecycle_archives import focused_plan,transient_failure,rate_limit_cooldown
from focused_coverage_audit import verify_coverage_audit

OUT=Path(__file__).resolve().parent/'training_data/lifecycle_v3'
def load(name):return json.loads((OUT/name).read_text())
def rows(name):return [json.loads(s) for s in (OUT/name).read_text().splitlines() if s.strip()]

class FocusBatchTests(unittest.TestCase):
 def test_archive_cooldown_respects_longer_retry_after_and_minimum_pause(self):
  from build_lifecycle_dataset import time
  r=dict(checked_at='2026-11-19T00:00:00+00:00',attempts=[dict(http_status=429,retry_after='7200')])
  self.assertEqual(rate_limit_cooldown([r]),time('2026-11-19T02:00:00+00:00'))
  r['attempts'][0]['retry_after']='1';self.assertEqual(rate_limit_cooldown([r]),time('2026-11-19T01:00:00+00:00'))
 def test_successful_probe_clears_only_the_locally_imposed_cooldown(self):
  from build_lifecycle_dataset import time
  limited=dict(checked_at='2026-11-19T00:00:00+00:00',attempts=[dict(http_status=429)])
  recovered=dict(checked_at='2026-11-19T00:10:00+00:00',attempts=[dict(kind='wayback_available',http_status=200,availability_response=dict(archived_snapshots={}))])
  self.assertIsNone(rate_limit_cooldown([limited,recovered]))
  limited['attempts'][0]['retry_after']='7200';self.assertEqual(rate_limit_cooldown([limited,recovered]),time('2026-11-19T02:00:00+00:00'))
 def test_shelved_events_do_not_enter_working_exports_or_eligible_generation(self):
  m=load('FOCUS_BATCH_DO_NOT_PROMPT.json');selected=set(m['selected_event_keys']);shelved={r['event_key'] for r in m['deferred_events']}
  self.assertEqual(len(selected),2);self.assertEqual(len(shelved),137);self.assertFalse(selected&shelved)
  self.assertEqual({p['event_key'] for p in rows('focus_batch/questions_REVIEW_ONLY.jsonl')},selected)
  self.assertFalse({r['event_key'] for r in load('teacher_eligible_checkpoints_DO_NOT_PROMPT.json')}&shelved)
  plan=[dict(event_id=k) for k in selected|shelved]
  self.assertEqual({p['event_id'] for p in focused_plan(plan,m)},selected)
 def test_completed_pilot_is_distinct_from_a_full_evaluation_dataset(self):
  status=load('focus_batch/STATUS.json')
  self.assertEqual(status['verified_labels'],2);self.assertEqual(status['evidence_review_complete_events'],2);self.assertEqual(status['evidence_ready_checkpoints'],10)
  self.assertEqual(status['training_ready_events'],2);self.assertEqual(status['approved_training_records'],10)
  self.assertFalse(load('RELEASE_READINESS.json')['release_ready'])
 def test_every_approved_input_is_bound_and_free_of_outcome_and_retrospective_audit_data(self):
  packets={p['checkpoint_id']:p for p in rows('checkpoint_packets_REVIEW_ONLY.jsonl')}
  forbidden={'adjudicated_label','target_outcome','terminal_resolution_audit','coverage_audit_documents','intervening_docket_entry_dates'}
  def visit(x):
   if isinstance(x,dict):
    self.assertFalse(set(x)&forbidden)
    for v in x.values():visit(v)
   elif isinstance(x,list):
    for v in x:visit(v)
  for r in rows('focus_batch/evidence_ready_checkpoint_inputs.jsonl'):
   self.assertEqual(r['input_sha256'],digest(frozen_input(packets[r['checkpoint_id']])));visit(r['input'])
 def test_june_crs_information_cannot_appear_in_the_earlier_checkpoint(self):
  ps=rows('focus_batch/evidence_ready_checkpoint_inputs.jsonl');early=next(r for r in ps if '20260605' in r['checkpoint_id']);later=next(r for r in ps if '20260612' in r['checkpoint_id'])
  self.assertFalse(any('LSB11419' in s['url'] for s in early['input']['reviewed_factual_notes']))
  self.assertTrue(any('LSB11419' in s['url'] for s in later['input']['reviewed_factual_notes']))
 def test_doctor_acceptance_date_prevents_post_resolution_forecasts(self):
  from build_lifecycle_dataset import time
  for p in rows('focus_batch/checkpoint_packets_REVIEW_ONLY.jsonl'):
   if '8d2bc0c7' in p['event_key']:
    self.assertLess(time(p['information_cutoff_utc']),time('2026-06-26'))
  label=load('focused_label_adjudications_DO_NOT_PROMPT.json')[0]
  self.assertEqual(len(label['supporting_sources']),4)
 def test_revised_offer_withholds_cancelled_strike_plans_but_preserves_history(self):
  packets=[p for p in rows('focus_batch/checkpoint_packets_REVIEW_ONLY.jsonl') if '8d2bc0c7' in p['event_key']]
  rule=load('opinion_scope_controls_DO_NOT_PROMPT.json')[0];hidden=set(rule['historical_fact_source_ids_to_withhold'])
  late=next(p for p in packets if '20260620' in p['checkpoint_id']);early=next(p for p in packets if '20260523' in p['checkpoint_id'])
  self.assertFalse(hidden&{s['source_id'] for s in late['reviewed_factual_notes']});self.assertTrue(hidden&{s['source_id'] for s in early['reviewed_factual_notes']})
  history=next(h for h in rows('event_histories_DO_NOT_PROMPT.jsonl') if '8d2bc0c7' in h['event_key']);self.assertTrue(hidden<={s['source_id'] for s in history['reviewed_evidence_timeline']})
 def test_missing_or_changed_docket_evidence_invalidates_coverage_review(self):
  doc=load('focused_coverage_audits_DO_NOT_PROMPT.json')[0];self.assertEqual(verify_coverage_audit(doc),[])
  changed=copy.deepcopy(doc);changed['payload_sha256']='0'*64;self.assertIn('coverage_audit_bytes_changed',verify_coverage_audit(changed))
  changed=copy.deepcopy(doc);changed['intervening_docket_entry_dates']=['2026-06-01'];self.assertIn('coverage_audit_intervening_entries_changed',verify_coverage_audit(changed))
  changed=copy.deepcopy(doc);changed['forecast_input_forbidden']=False;self.assertIn('coverage_audit_type_invalid',verify_coverage_audit(changed))
 def test_archive_rate_failures_are_retriable_but_successful_bytes_are_preserved(self):
  r=dict(attempts=[dict(http_status=429)]);self.assertTrue(transient_failure(r))
  r['review_payload_file']='immutable.bin';self.assertFalse(transient_failure(r))
  self.assertFalse(transient_failure(dict(attempts=[dict(http_status=404)])))

if __name__=='__main__':unittest.main()
