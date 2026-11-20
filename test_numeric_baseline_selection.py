import copy
import json
import unittest
from pathlib import Path
from select_numeric_baseline_events import validate_observation, main

class NumericBaselineSelectionTests(unittest.TestCase):
    def setUp(self):
        self.q=dict(question='Will X happen?',market_info_resolution_criteria='Yes if X occurs.',freeze_datetime_value='0.3',freeze_datetime='2026-05-01T00:00:00Z')
        self.event=dict(question=self.q['question'],resolution_criteria=self.q['market_info_resolution_criteria'])
        self.control=dict(forecast_exclusion_at_or_after_utc='2026-06-01T00:00:00Z')
        self.published='2026-05-10T00:00:00Z'
    def check(self,q=None,published=None):
        return validate_observation(q or self.q,self.event,self.control,published or self.published)
    def test_valid_public_number(self):
        self.assertIsNone(self.check())
    def test_missing_nonfinite_and_nonprobability_numbers_rejected(self):
        for v in [None,True,'nan','inf','30',-0.1,1.1]:
            q=copy.deepcopy(self.q);q['freeze_datetime_value']=v
            self.assertIsNotNone(self.check(q))
    def test_proxy_or_missing_rules_rejected(self):
        for v in ['N/A','','Yes if X or Y occurs.']:
            q=copy.deepcopy(self.q);q['market_info_resolution_criteria']=v
            self.assertIsNotNone(self.check(q))
    def test_settlement_and_late_publication_rejected(self):
        q=copy.deepcopy(self.q);q.update(freeze_datetime_value=1,freeze_datetime='2026-06-01T00:00:00Z')
        self.assertIsNotNone(self.check(q,'2026-06-02T00:00:00Z'))
        self.assertIsNotNone(self.check(published='2026-06-01T00:00:00Z'))
    def test_impossible_observation_date_rejected(self):
        self.assertIsNotNone(self.check(published='2026-04-30T00:00:00Z'))
    def test_published_corpus_partition_and_no_synthetic_baselines(self):
        root=Path(__file__).resolve().parent/'training_data/numeric_baseline_v1'
        get=lambda name:[json.loads(x) for x in (root/name).read_text().splitlines()]
        eligible=get('questions_REVIEW_ONLY.jsonl');excluded=get('excluded_events_DO_NOT_PROMPT.jsonl')
        a={r['event_key'] for r in eligible};b={r['event_key'] for r in excluded}
        self.assertFalse(a&b);self.assertEqual(len(a|b),139)
        self.assertEqual(len(a),43)
        self.assertTrue(all(not r['training_ready'] for r in eligible))
        self.assertFalse((root/'approved_training_export.jsonl').read_text())
        for r in get('numerical_baselines_REVIEW_ONLY.jsonl'):
            self.assertIn(r['event_key'],a)
            self.assertTrue(r['frozen_public_file_url'].startswith('https://raw.githubusercontent.com/forecastingresearch/forecastbench-datasets/'))
            self.assertGreaterEqual(r['public_availability_bound_utc'],r['observed_at_utc'])
    def test_legacy_generator_cannot_spend(self):
        from generate_focused_teachers import run
        with self.assertRaisesRegex(RuntimeError,'correction-only'):
            run()

if __name__=='__main__':unittest.main()
