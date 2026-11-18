import datetime as dt
import json
from pathlib import Path
import unittest
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/btf3'

def packets():return list(map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines()))

class BTF3Tests(unittest.TestCase):
 def test_at_least_100_distinct_selected_events(self):
  rows=packets();self.assertGreaterEqual(len(rows),100)
  self.assertEqual(len({r['question_id'] for r in rows}),len(rows))
  self.assertEqual(len({r['family'] for r in rows}),len(rows))
  self.assertLess(len({r['correlation_cluster'] for r in rows}),len(rows))
  for r in rows:
   self.assertNotIn(r['topic'],['sport','sports','weather'])
   self.assertFalse(r['training_ready']);self.assertFalse(r['model_test_allowed'])

 def test_outcomes_and_ai_baseline_do_not_enter_packets(self):
  for r in packets():
   for key in ['resolution','resolution_explanation','sota_forecast_probability','sota_summary_rationale']:
    self.assertNotIn(key,r)
   self.assertIsNone(r['human_consensus_probability'])
   self.assertTrue(r['dataset_ai_baseline_is_not_human_consensus'])
   self.assertFalse(r['overview_provenance']['independently_reconstructed'])

 def test_cutoff_is_present_date_not_later_day_end(self):
  for r in packets():
   c=dt.datetime.fromisoformat(r['information_cutoff_utc'])
   self.assertGreater(c,dt.datetime(2026,3,1,tzinfo=dt.timezone.utc))
   dayend=dt.datetime.fromisoformat(r['dataset_date_cutoff_end_NOT_used_as_forecast_cutoff']).replace(tzinfo=dt.timezone.utc)
   self.assertLess(c,dayend)
   self.assertGreater(r['horizon_days'],0)

 def test_separate_labels_have_exact_selected_ids(self):
  labels=list(map(json.loads,(OUT/'outcomes_DO_NOT_PROMPT.jsonl').read_text().splitlines()))
  self.assertEqual({r['event_key'] for r in labels},{r['event_key'] for r in packets()})
  self.assertTrue(all(r['resolution'] in [0.,1.] and r['forecast_input_forbidden'] for r in labels))

 def test_source_index_is_only_an_unverified_lead(self):
  for r in map(json.loads,(OUT/'source_leads_REVIEW_QUEUE.jsonl').read_text().splitlines()):
   self.assertFalse(r['opinion_admitted']);self.assertFalse(r['expertise_verified'])
   self.assertFalse(r['historical_body_retrieved'])
   self.assertLess(dt.datetime.fromisoformat(r['date_scraped'].replace('Z','+00:00')).replace(tzinfo=dt.timezone.utc),dt.datetime.fromisoformat(r['cutoff'].replace('Z','+00:00')))

 def test_requested_model_budget_starts_unspent(self):
  p=json.loads((OUT/'model_experiment_policy.json').read_text())
  self.assertEqual(p['requested_model'],'qwen/qwen3.5-9b')
  self.assertEqual(p['user_authorized_spending_cap_usd'],5)
  self.assertEqual(p['spent_usd'],0)
  self.assertEqual(p['inference_requests_sent'],0)

class BTF3OpinionTests(unittest.TestCase):
 def test_reviewed_arguments_do_not_invent_consensus(self):
  rows=list(map(json.loads,(OUT/'weighted_opinion_packets_REVIEW_ONLY.jsonl').read_text().splitlines()))
  self.assertEqual(len(rows),100)
  from collections import Counter
  for r in rows:
   self.assertIsNone(r['source_based_human_probability_consensus'])
   self.assertFalse(r['training_ready']);self.assertFalse(r['model_test_allowed'])
   groups=Counter()
   for s in r['expert_opinions']+r['public_opinions']:
    self.assertIsNone(s['reported_exact_target_probability'])
    self.assertTrue(s['published_reasons']);self.assertTrue(s['counterarguments_and_limits'])
    capture=dt.datetime.strptime(s['capture_timestamp'],'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
    self.assertLess(capture,dt.datetime.fromisoformat(r['information_cutoff_utc']))
    self.assertAlmostEqual(s['uncapped_weight'],s['base_weight']*s['specificity']*s['evidence_support'])
    self.assertGreaterEqual(s['argument_priority_weight'],0)
    groups[s['independence_group']]+=s['argument_priority_weight']
   self.assertTrue(all(w<=3.0000001 for w in groups.values()))
 def test_all_review_locators_accepted(self):
  audits=json.loads((OUT/'opinion_review_audit.json').read_text())
  self.assertGreaterEqual(len(audits),15)
  self.assertTrue(all(not r['errors'] for r in audits))
