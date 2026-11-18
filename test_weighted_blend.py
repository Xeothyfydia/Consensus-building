import unittest
from evaluate_weighted_blend import fit_weight, summarize


def row(ai, crowd, y):
    return {'probabilities': {'initial_ai': ai, 'dated_crowd_proxy': crowd}, 'provider_outcome': y, 'event_family': 'example'}


class BlendTests(unittest.TestCase):
    def test_complementary_but_worse_solo(self):
        rows = [row(.9, .4, 1), row(.7, .1, 0)]
        w = fit_weight(rows)['weight']
        self.assertAlmostEqual(w, .24 / .61)
        score = summarize(rows, w)
        self.assertLess(score['blend_brier'], score['crowd_brier'])
        self.assertLess(score['blend_brier'], score['ai_brier'])
        self.assertGreater(score['ai_brier'], score['crowd_brier'])

    def test_boundary_and_identical(self):
        self.assertEqual(fit_weight([row(.5, .72, 1)])['weight'], 0)
        self.assertEqual(fit_weight([row(.9, .1, 1)])['weight'], 1)
        self.assertEqual(fit_weight([row(.3, .3, 0)])['weight'], 0)
        with self.assertRaises(ValueError):
            fit_weight([])
