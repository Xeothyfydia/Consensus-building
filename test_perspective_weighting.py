import json
from pathlib import Path
import unittest
from perspective_weighting import weighted_probability,opinion_weight
from build_checkpoint_narratives import public_views

class PerspectiveTests(unittest.TestCase):
    def estimate(self,p,group,tier='verified_relevant_expert'):
        return {'probability':p,'independence_group':group,'commentator_tier':tier,'exact_event_match_verified':True,'probability_quote_verified':True,'temporal_verified':True,'human_authorship_verified':True}
    def test_large_public_volume_cannot_overwhelm_experts(self):
        rows=[self.estimate(.8,'expert-a'),self.estimate(.8,'expert-b')]+[self.estimate(0,'public-'+str(i),'unverified_commentator') for i in range(100)]
        result=weighted_probability(rows)
        self.assertAlmostEqual(result['probability'],.64)
        self.assertEqual(result['public_share'],.2)
    def test_expert_reposts_do_not_add_weight(self):
        rows=[self.estimate(.2,'a'),self.estimate(.8,'b')]
        expected=weighted_probability(rows)['probability']
        rows.extend([self.estimate(.2,'a') for _ in range(50)])
        self.assertAlmostEqual(weighted_probability(rows)['probability'],expected)
    def test_public_repost_of_expert_is_not_new_group(self):
        rows=[self.estimate(.6,'a'),self.estimate(.6,'b'),self.estimate(.6,'a','unverified_commentator')]
        self.assertEqual(weighted_probability(rows)['public_groups'],0)
    def test_one_expert_is_insufficient(self):
        self.assertIsNone(weighted_probability([self.estimate(.8,'a')])['probability'])
    def test_future_or_wrong_target_or_unverified_quote_excluded(self):
        for field in ['temporal_verified','exact_event_match_verified','probability_quote_verified','human_authorship_verified']:
            row=self.estimate(.7,'b');row[field]=False
            self.assertIsNone(weighted_probability([self.estimate(.5,'a'),row])['probability'])
    def test_reader_does_not_inherit_expert_author_status(self):
        source={'source_id':'S1','archive_url':'https://example.org/archive','capture_timestamp':'20261002000000','source_class':'analyst','commentator_tier':'verified_relevant_expert','public_commentary':[{'speaker':'Reader','view':'Disagrees','reason':'Privacy concern'}]}
        self.assertEqual(opinion_weight(source),3)
        self.assertEqual(public_views([source])[0]['opinion_weight'],1)
    def test_primary_document_is_not_a_probability_vote(self):
        self.assertEqual(opinion_weight({'source_class':'factual_context','commentator_tier':'verified_relevant_expert'}),0)
    def test_community_prediction_does_not_enter_initial_facts(self):
        rows=[json.loads(s) for s in (Path(__file__).resolve().parent/'training_data/checkpoints.jsonl').read_text().splitlines()]
        public=[s for r in rows for s in r.get('public_sources',[])]
        self.assertTrue(public)
        for row in rows:
            self.assertTrue(all(s['source_class']=='factual_context' for s in row['factual_sources']))
            self.assertTrue(all(s['source_class']=='public_commentary' for s in row.get('public_sources',[])))
            for s in row.get('public_sources',[]):self.assertLess(s['capture_timestamp'],row['information_cutoff_utc'][:19].replace('-','').replace(':','').replace('T',''))

if __name__=='__main__':unittest.main()
