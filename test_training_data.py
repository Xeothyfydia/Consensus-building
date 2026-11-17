"""Leakage boundaries and rationale validation are safety-critical dataset behavior."""
import copy
import json
import unittest
from pathlib import Path
from unittest.mock import patch
import generate_training_teachers as teacher
from prepare_training_checkpoints import eligible,parse

DATA=Path(__file__).resolve().parent/'training_data'
class TrainingTests(unittest.TestCase):
    def test_capture_boundary(self):
        source={'capture_timestamp':'20260510000000'}
        self.assertFalse(eligible(source,'2026-05-10T00:00:00Z'))
        self.assertTrue(eligible(source,'2026-05-10T00:00:01Z'))
    def test_future_publication_is_excluded(self):
        self.assertFalse(eligible({'capture_timestamp':'20260509000000','publication_date':'2026-05-11'},'2026-05-10T00:00:00Z'))
    def test_invalid_capture_is_excluded(self):
        self.assertFalse(eligible({'capture_timestamp':'bad'},'2026-05-10T00:00:00Z'))
    def test_missing_reasons_and_invented_ids_rejected(self):
        self.assertTrue(teacher.errors({'probability':.5},{'S1'},'initial'))
        reason={'source_id':'invented','evidence':'Enough text describing evidence','effect':'Enough text describing relevance'}
        self.assertTrue(teacher.errors({'probability':.5,'reasons':[reason,reason]},{'S1'},'initial'))
    def test_human_probability_invention_rejected(self):
        obj={'probability':.6,'reasons':[{'source_id':'S1','evidence':'An actual supplied published view','effect':'Relevance with stated limitations'}]}
        self.assertTrue(teacher.errors(obj,{'S1'},'human'))
    def test_reasoning_repair_receives_same_evidence(self):
        packet={'checkpoint_id':'example','factual_sources':[{'source_id':'S1','summary':'Fact','published_reasons':['Fact'],'limitations':[]}],'information_cutoff_utc':'2026-05-10T00:00:00Z','question':'Question','resolution_criteria':'Criteria'}
        reason={'source_id':'S1','evidence':'Specific factual source evidence','effect':'Explained direction of probability'}
        valid={'probability':.4,'reasons':[reason,reason]}
        with patch.object(teacher.pilot,'call',side_effect=[{'probability':.4},valid]) as call:
            result=teacher.generate(packet,'initial')
        self.assertEqual(result['repair_reprompts'],1)
        self.assertEqual(call.call_args_list[0].args[3]['sources'],call.call_args_list[1].args[3]['sources'])
        self.assertIn('repair_instruction',call.call_args_list[1].args[3])
    def test_generated_packets_temporal_and_split_boundaries(self):
        packets=[json.loads(s) for s in (DATA/'checkpoints.jsonl').read_text().splitlines()]
        labels={r['event_key']:r for r in map(json.loads,(DATA/'outcome_labels_DO_NOT_PROMPT.jsonl').read_text().splitlines())}
        families={}
        for p in packets:
            cutoff=p['information_cutoff_utc']
            self.assertLess(parse(p['definition_commit_timestamp']),parse(cutoff))
            self.assertLess(parse(cutoff),parse(labels[p['event_key']]['resolution_date'][:10]+'T00:00:00Z'))
            for s in p['factual_sources']+p['analyst_sources']:self.assertTrue(eligible(s,cutoff))
            for s in p['factual_sources']:self.assertEqual(s['source_class'],'factual_context')
            self.assertNotIn('resolution',p)
            self.assertNotIn('resolved_value',p)
            self.assertIsNone(p['human_consensus']['expert_consensus_probability'])
            families.setdefault(p['event_family'],set()).add(p['provisional_split'])
        self.assertTrue(all(len(s)==1 for s in families.values()))

if __name__=='__main__':unittest.main()
