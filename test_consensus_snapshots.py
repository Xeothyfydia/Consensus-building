import unittest
from build_consensus_snapshots import before,eligible_source

class SnapshotTimingTests(unittest.TestCase):
    def test_publication_at_cutoff_is_not_prior(self):
        self.assertFalse(before('2026-05-11T00:00:00Z','2026-05-11T00:00:00+00:00'))
        self.assertTrue(before('2026-05-10T00:07:31Z','2026-05-11T00:00:00+00:00'))
    def test_old_article_with_future_capture_is_not_backfilled(self):
        row={'publication_date':'2026-03-12','capture_timestamp':'20260421234521'}
        self.assertFalse(eligible_source(row,'2026-03-30T00:00:00+00:00'))
        self.assertTrue(eligible_source(row,'2026-04-27T00:00:00+00:00'))
    def test_undated_and_late_published_sources_rejected(self):
        self.assertFalse(eligible_source({},'2026-05-11T00:00:00+00:00'))
        self.assertFalse(eligible_source({'capture_timestamp':'20260401000000','publication_date':'2026-05-12'},'2026-05-11T00:00:00+00:00'))

if __name__=='__main__':unittest.main()
