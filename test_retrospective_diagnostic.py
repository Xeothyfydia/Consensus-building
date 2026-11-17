import unittest
from retrospective_diagnostic import packet
from pilot import valid_probability

class RetrospectiveInputTests(unittest.TestCase):
    def test_frozen_baseline_can_be_averaged_with_model_probability(self):
        # Upstream serializes this binary baseline as a string. It must remain
        # a usable numeric probability when forming the prespecified average.
        p=packet()
        self.assertTrue(valid_probability(p['baseline']['probability']))
        self.assertAlmostEqual((0.35+p['baseline']['probability'])/2,0.535)

if __name__=='__main__':unittest.main()
