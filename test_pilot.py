import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pilot


class PilotTests(unittest.TestCase):
    def test_probability_validation_rejects_bool_nan_and_out_of_range(self):
        for value in (True, float('nan'), float('inf'), -0.1, 1.1, '0.5', None):
            self.assertFalse(pilot.valid_probability(value))
        for value in (0, 0.5, 1):
            self.assertTrue(pilot.valid_probability(value))

    def test_independent_context_cannot_leak_archived_forecast(self):
        q = {'question': 'Event?', 'market_info_resolution_criteria': 'YES if X',
             'market_info_close_datetime': '2027-01-01',
             'background': 'Experts assign probability 0.99',
             'freeze_datetime_value': '0.99'}
        p = {'as_of': '2026-11-16', 'common': [],
             'analysts': [{'note': 'Expert probability 0.99'}]}
        context = pilot.context(q, p)
        self.assertNotIn('0.99', str(context))
        self.assertNotIn('analysts', context)

    def test_price_guard_rejects_priced_free_alias(self):
        models = [{'id': m, 'pricing': {'prompt': '0', 'completion': '0'}}
                  for m in pilot.MODELS]
        models[0]['pricing']['completion'] = '0.01'
        with patch.object(pilot, 'get', return_value={'data': models}):
            with self.assertRaises(RuntimeError):
                pilot.check_free()

    def test_brier_known_values(self):
        self.assertEqual(pilot.brier(0.8, 0), 0.6400000000000001)
        self.assertAlmostEqual(pilot.brier(0.8, 1), 0.04)
        with self.assertRaises(ValueError):
            pilot.brier(0.8, 0.8)

    def test_changed_request_cannot_reuse_cached_forecast(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            pilot.write(out / 'example.json', {'request_sha256': 'different',
                        'status': 'ok', 'output': {'probability': 0.9}})
            with self.assertRaisesRegex(RuntimeError, 'Changed request'):
                pilot.call(out, 'example', pilot.MODELS[0], {'task': 'changed'}, 'forecast')

    def test_effects_average_models_within_question(self):
        rows = [{'id': 'A', 'scores': {'two_prong': 0.1, 'consensus_only': 0.2}},
                {'id': 'A', 'scores': {'two_prong': 0.3, 'consensus_only': 0.2}},
                {'id': 'B', 'scores': {'two_prong': 0.1, 'consensus_only': 0.5}}]
        result = pilot.paired_effects(rows)['consensus_only']
        self.assertEqual(result['question_count'], 1)
        self.assertAlmostEqual(result['mean_brier_difference'], 0)


if __name__ == '__main__':
    unittest.main()
