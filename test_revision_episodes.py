import collections
import json
from pathlib import Path
import unittest
from generate_revision_episodes import validate,retrieve,response_schema,revision_grid
from prepare_training_checkpoints import eligible,parse
ROOT=Path(__file__).resolve().parent
V2=ROOT/'training_data/v2'
def rows(name):return [json.loads(s) for s in (V2/name).read_text().splitlines()]
class RevisionEpisodeTests(unittest.TestCase):
    def test_decoder_couples_hold_with_exact_crowd_value(self):
        schema=response_schema({'S1'},.3)
        hold,adjust=schema['oneOf']
        self.assertEqual(hold['properties']['probability']['enum'],[.3])
        self.assertEqual(hold['properties']['decision']['const'],'hold')
        self.assertEqual(adjust['properties']['decision']['const'],'adjust')
        self.assertTrue(all(abs(p-.3)<=.050000001 and p!=.3 for p in adjust['properties']['probability']['enum']))
        self.assertEqual(adjust['properties']['evidence_ids']['minItems'],1)
    def test_revision_cannot_move_more_than_five_points(self):
        output={'probability':.7,'reason':'A source gives an explicit relevant fact.','decision':'adjust','evidence_ids':['S1']}
        self.assertTrue(validate(output,{'S1'},.3))
    def test_hold_must_equal_consensus_not_initial_estimate(self):
        output={'probability':.4,'reason':'No new material evidence justifies changing C.','decision':'hold','evidence_ids':[]}
        self.assertTrue(validate(output,{'S1'},.3))
        output['probability']=.3;self.assertEqual(validate(output,{'S1'},.3),[])
    def test_consensus_is_not_a_factual_source(self):
        output={'probability':.31,'reason':'The market quote itself supports a move.','decision':'adjust','evidence_ids':['C']}
        self.assertTrue(validate(output,{'S1'},.3))
    def test_small_disagreement_does_not_claim_archive_search(self):
        e={'consensus':{'crowd_proxy':{'probability':.5}},'question':'Example question','factual_sources':[{'source_id':'S1','summary':'Fact'},{'source_id':'S2','summary':'Other fact'}]}
        trace,selected=retrieve(e,e['factual_sources'][:1],.55)
        self.assertFalse(trace['triggered']);self.assertEqual(selected,[])
    def test_search_returns_only_additional_reviewed_facts(self):
        e={'consensus':{'crowd_proxy':{'probability':.2}},'question':'Example question','factual_sources':[{'source_id':'S1','summary':'Fact'},{'source_id':'S2','summary':'Other fact'}]}
        trace,selected=retrieve(e,e['factual_sources'][:1],.6)
        self.assertTrue(trace['triggered']);self.assertEqual([s['source_id'] for s in selected],['S2']);self.assertFalse(trace['novel_to_real_human_consensus_verified'])
    def test_all_screened_packets_precede_registry_boundaries(self):
        registry={r['event_key']:r for r in json.loads((V2/'timing_registry.json').read_text())}
        for p in rows('screened_checkpoints.jsonl'):
            boundary=registry[p['event_key']]['generation_before_utc'];self.assertIsNotNone(boundary);self.assertLess(parse(p['information_cutoff_utc']),parse(boundary))
            for s in p['factual_sources']+p['analyst_sources']+p.get('public_sources',[]):self.assertTrue(eligible(s,p['information_cutoff_utc']))
    def test_selected_episodes_are_unique_events_and_not_heldout(self):
        packets=rows('revision_episode_packets.jsonl');self.assertGreater(len(packets),2);self.assertEqual(len(packets),len({p['event_key'] for p in packets}))
        for p in packets:
            self.assertNotIn(p['partition'],['validation_locked','test_locked']);self.assertNotIn('resolved_to',p);self.assertNotIn('provider_recorded_day',p);self.assertNotIn('generation_before_utc',p)
    def test_family_partitions_do_not_cross_cohort_and_reserve(self):
        data=json.loads((V2/'partition_manifest.json').read_text());seen=collections.defaultdict(set)
        mapping={'train_candidate':'train','future_training_candidate':'train','validation_locked':'validation','future_validation_reserve':'validation','test_locked':'test','future_test_reserve':'test','development_exposed':'development','future_development_exposed':'development'}
        for r in data['current_cohort']+data['reserve']:seen[r['event_family']].add(mapping[r['partition']])
        self.assertTrue(all(len(v)==1 for v in seen.values()))
    def test_model_is_pinned_before_all_episode_dates(self):
        m=json.loads((V2/'gguf_model_manifest.json').read_text());self.assertEqual(len(m['file_sha256']),64);self.assertEqual(len(m['revision']),40)
        for p in rows('revision_episode_packets.jsonl'):self.assertLess(parse(m['revision_date']),parse(p['information_cutoff_utc']))
if __name__=='__main__':unittest.main()
