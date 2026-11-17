import datetime as dt
import json
import unittest
from checkpoint_forecasts import prepare

class CheckpointPacketTests(unittest.TestCase):
    def test_six_packets_isolate_cutoffs_and_definitions(self):
        packets=prepare();self.assertEqual(len(packets),6)
        for p in packets:
            for s in p['human_registry']+p['context_sources']:
                stamp=dt.datetime.strptime(s['capture_timestamp'],'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
                self.assertLess(stamp,dt.datetime.fromisoformat(p['information_cutoff_utc']))
            self.assertNotIn('resolved_to',json.dumps(p))
    def test_explicit_probabilities_are_withheld_from_initial_analysts(self):
        for p in prepare():
            for source in p['initial_analyst_reasoning']:
                self.assertNotIn('reported_probability',source)
                self.assertNotIn('reported_event',source)
    def test_pre_release_cutoffs_are_flagged(self):
        p=prepare()
        self.assertEqual([r['information_cutoff_utc'][:10] for r in p if not r['model_release_precedes_cutoff']],['2026-03-30','2026-04-13'])

if __name__=='__main__':unittest.main()
