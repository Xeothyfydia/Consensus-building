import collections,datetime as dt,json,unittest
from pathlib import Path
from build_lifecycle_dataset import AS_OF,time
OUT=Path(__file__).resolve().parent/'training_data/lifecycle_v3'
def rows(name):return list(map(json.loads,(OUT/name).read_text().splitlines()))
class LifecycleTests(unittest.TestCase):
 def test_forecast_windows_start_at_source_bound_forecasting_anchors(self):
  from build_lifecycle_episode_anchors import validate_anchor
  anchors={r['event_key']:r for r in json.loads((OUT/'forecast_episode_anchors_DO_NOT_PROMPT.json').read_text())}
  for c in json.loads((OUT/'event_window_controls_DO_NOT_PROMPT.json').read_text()):
   anchor=anchors[c['event_key']];validate_anchor(anchor)
   self.assertEqual(time(c['history_start_proposal_utc']),time(anchor['forecast_start_utc']))
   self.assertLessEqual(time(c['earlier_background_start_proposal_utc']),time(c['history_start_proposal_utc']))
 def test_original_forecasts_without_defensible_pre_resolution_windows_are_quarantined(self):
  removed=json.loads((OUT/'removed_events_DO_NOT_PROMPT.json').read_text())
  quarantined=[r for r in removed if r['removal_category']=='forecast_date_not_verifiably_before_resolution']
  self.assertEqual(len(quarantined),8)
  checkpoints={r['event_key'] for r in rows('checkpoint_packets_REVIEW_ONLY.jsonl')}
  self.assertFalse(checkpoints&{r['event_key'] for r in quarantined})
 def test_removed_events_cannot_enter_active_or_checkpoint_exports(self):
  active={r['event_key'] for r in rows('active_questions_REVIEW_ONLY.jsonl')};removed={r['event_key'] for r in json.loads((OUT/'removed_events_DO_NOT_PROMPT.json').read_text())}
  self.assertEqual(len(active),139);self.assertEqual(len(removed),21);self.assertFalse(active&removed)
  self.assertEqual({r['event_key'] for r in rows('checkpoint_packets_REVIEW_ONLY.jsonl')}-active,set())
  for prefix in ['btf3:c8fd01f6','btf3:9aa90ddb','btf3:f3d67bd2','metaculus:44553','kalshi:CONTROLS-2026-D']:
   self.assertTrue(any(k.startswith(prefix) for k in removed))
 def test_market_close_is_not_used_as_actual_event_resolution(self):
  active={r['event_key'] for r in rows('active_questions_REVIEW_ONLY.jsonl')}
  self.assertIn('manifold:p5usQPdOgZ',active) # December market close, September completed election.
  for r in json.loads((OUT/'event_window_controls_DO_NOT_PROMPT.json').read_text()):self.assertLessEqual(time(r['provider_resolution_or_deadline_utc']),AS_OF)
 def test_sources_and_checkpoints_obey_strict_bounds(self):
  controls={r['event_key']:r for r in json.loads((OUT/'event_window_controls_DO_NOT_PROMPT.json').read_text())}
  for r in rows('checkpoint_packets_REVIEW_ONLY.jsonl'):
   cutoff=time(r['information_cutoff_utc']);self.assertLess(cutoff,time(controls[r['event_key']]['forecast_exclusion_at_or_after_utc']))
   for s in r['reviewed_factual_notes']+r['expert_opinions']+r['public_or_stakeholder_opinions']:
    capture=dt.datetime.strptime(s['capture_timestamp'],'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc);self.assertLess(capture,cutoff)
 def test_lifecycle_packets_exclude_hindsight_metadata(self):
  forbidden={'resolution','resolved_to','adjudicated_label','provider_label','dataset_overview','background','reviewed_evidence_timeline','forecast_exclusion_at_or_after_utc','history_collection_end_exclusive_utc','sequence','phase'}
  def visit(v):
   if isinstance(v,dict):
    self.assertFalse(forbidden&v.keys())
    for x in v.values():visit(x)
   elif isinstance(v,list):
    for x in v:visit(x)
  approved={r['checkpoint_id'] for r in rows('approved_training_export.jsonl')}
  for r in rows('checkpoint_packets_REVIEW_ONLY.jsonl'):
   visit(r);self.assertEqual(r['training_ready'],r['checkpoint_id'] in approved);self.assertFalse(r['model_test_allowed'])
  for r in rows('approved_training_export.jsonl'):
   visit(r['initial_input']);visit(r['baseline_input']);visit(r['correction_input'])
   self.assertIn(r['target_outcome'],[0,1])
 def test_weekly_schedule_includes_early_middle_and_late_proposals(self):
  controls={r['event_key']:r for r in json.loads((OUT/'event_window_controls_DO_NOT_PROMPT.json').read_text())};by=collections.defaultdict(list)
  for r in rows('checkpoint_plan_DO_NOT_PROMPT.jsonl'):by[r['event_key']].append(time(r['information_cutoff_utc']))
  for key,cuts in by.items():
   start=time(controls[key]['history_start_proposal_utc']);end=time(controls[key]['forecast_exclusion_at_or_after_utc']);self.assertLess(min(cuts)-start,dt.timedelta(days=1));self.assertLessEqual(end-max(cuts),dt.timedelta(days=1))
   if end-start>dt.timedelta(days=21):self.assertTrue(any(start+dt.timedelta(days=7)<c<end-dt.timedelta(days=7) for c in cuts))
 def test_actual_criteria_deadlines_override_expected_resolution_dates(self):
  from build_lifecycle_dataset import btf_deadline_end
  cases=[('875db6ec','23:59 UTC','2026-07-01T00:00:00+00:00'),('9e6a11d8','11:59 PM Eastern Time','2026-07-01T04:00:00+00:00'),('ab3eb23a','23:59 BRT (UTC-3)','2026-07-01T03:00:00+00:00'),('09292f3e','23:59 UTC','2026-06-16T00:00:00+00:00')]
  for prefix,criteria,expected in cases:
   self.assertEqual(btf_deadline_end(dict(event_key='btf3:'+prefix,criteria=criteria,raw={'region':'test'})),time(expected))
 def test_proxy_is_withheld_until_documented_availability(self):
  for p in rows('checkpoint_packets_REVIEW_ONLY.jsonl'):
   for r in p['dated_crowd_proxies_not_exact_consensus']:
    self.assertLess(time(r['available_no_later_than_utc']),time(p['information_cutoff_utc']))
    self.assertFalse(r['expert_consensus'])
 def test_curated_archive_paraphrases_have_verifiable_locators(self):
  from curate_lifecycle_facts import validate
  notes=json.loads((OUT/'reviewed_fact_specs.json').read_text())
  self.assertGreaterEqual(len(notes),5)
  for r in notes:validate(r)
 def test_italian_forecasts_stop_before_committee_decision(self):
  packets=[p for p in rows('checkpoint_packets_REVIEW_ONLY.jsonl') if p['event_key'].startswith('btf3:8a03f5c1')]
  self.assertTrue(packets)
  for p in packets:self.assertLess(time(p['information_cutoff_utc']),time('2026-06-24'))
 def test_conversion_order_does_not_resolve_court_injunction_question(self):
  control=next(c for c in json.loads((OUT/'event_window_controls_DO_NOT_PROMPT.json').read_text()) if c['event_key'].startswith('btf3:92c5747b'))
  self.assertEqual(time(control['forecast_exclusion_at_or_after_utc']),time('2026-07-01'))
 def test_excluded_versions_and_outcomes_never_enter_forecast_sources(self):
  excluded={r['payload_sha256'] for r in json.loads((OUT/'source_review_decisions_DO_NOT_PROMPT.json').read_text())}
  excluded.update(r['payload_sha256'] for r in json.loads((OUT/'label_adjudications_DO_NOT_PROMPT.json').read_text()))
  for p in rows('checkpoint_packets_REVIEW_ONLY.jsonl'):
   for r in p['reviewed_factual_notes']+p['expert_opinions']+p['public_or_stakeholder_opinions']:self.assertNotIn(r['payload_sha256'],excluded)
 def test_misattributed_capture_is_rejected(self):
  from curate_lifecycle_facts import validate
  r=json.loads((OUT/'reviewed_fact_specs.json').read_text())[0].copy();r['capture_timestamp']='20200101000000';r['archive_url']='https://web.archive.org/web/'+r['capture_timestamp']+'/'+r['url']
  with self.assertRaisesRegex(ValueError,'not bound'):validate(r)
 def test_attributed_arguments_are_not_invented_probabilities(self):
  from curate_lifecycle_facts import validate
  for r in json.loads((OUT/'reviewed_opinion_specs.json').read_text()):
   validate(r);self.assertTrue(r['author']);self.assertTrue(r['published_reasons']);self.assertIsNone(r['probability']);self.assertTrue(r['probability_not_stated'])
 def test_outcome_support_is_checked_against_exact_question(self):
  from curate_lifecycle_labels import validate_label
  for r in json.loads((OUT/'label_adjudications_DO_NOT_PROMPT.json').read_text()):
   validate_label(r);bad=dict(r,criteria_sha256='incorrect')
   with self.assertRaisesRegex(ValueError,'criteria mismatch'):validate_label(bad)
 def test_html_reading_preserves_declared_legacy_encoding(self):
  from extract_lifecycle_reading_aids import decode_html
  body=b'<meta charset="windows-1252"><p>Non \xe8 prevista</p>'
  self.assertIn('Non è prevista',decode_html(body))
 def test_reason_weights_recomputed_at_each_checkpoint(self):
  for r in rows('checkpoint_packets_REVIEW_ONLY.jsonl'):
   totals=collections.Counter()
   for s in r['expert_opinions']+r['public_or_stakeholder_opinions']:totals[s['independence_group']]+=s['argument_priority_weight']
   self.assertTrue(all(x<=3+1e-9 for x in totals.values()))
if __name__=='__main__':unittest.main()
