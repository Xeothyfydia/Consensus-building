import json
import re
import unittest
from three_model_senate_test import make_packet

class SharedSenatePacketTests(unittest.TestCase):
    def test_target_and_baseline_have_matching_original_event(self):
        p=make_packet();self.assertEqual(p['event_id'],'CONTROLS-2026-D');self.assertAlmostEqual(p['crowd']['probability'],.61)
    def test_initial_inputs_do_not_contain_human_probability_or_outcome(self):
        p=make_packet();text=json.dumps(p['initial_evidence'])
        self.assertIsNone(re.search(r'\b57(?:\.0)?\s*%|\b0\.57\b',text));self.assertNotIn('reported_probability',text);self.assertNotIn('reported_model_projection',text);self.assertNotIn('resolved_to',json.dumps(p))
    def test_archives_precede_cutoff(self):
        p=make_packet()
        self.assertTrue(all(s['capture_timestamp']<'20261025000000' for s in p['human_registry']+p['archive_context']))

if __name__=='__main__':unittest.main()
