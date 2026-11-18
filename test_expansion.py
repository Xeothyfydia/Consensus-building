"""Admission and split-preservation checks for the new research queue."""
import datetime as dt
import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/expansion'

class ExpansionTests(unittest.TestCase):
    def test_scope_and_split_preservation(self):
        rows=list(map(json.loads,(OUT/'independent_event_candidates.jsonl').read_text().splitlines()))
        reserve={r['event_key']:r for r in json.loads((ROOT/'training_data/v2/partition_manifest.json').read_text())['reserve']}
        self.assertEqual(len(rows),34)
        self.assertNotIn('metaculus:41090',{r['event_key'] for r in rows})
        self.assertNotIn('metaculus:43992',{r['event_key'] for r in rows})
        for r in rows:
            self.assertEqual(r['preserved_reserve_partition'],reserve[r['event_key']]['partition'])
            self.assertFalse(r['generation_allowed'])
            self.assertNotIn('platform_label',r)
            self.assertNotIn('resolved_to',r)
        ontario=[r for r in rows if r['proposed_family']=='ontario-municipal-elections-2026']
        self.assertEqual(len(ontario),2)

    def test_original_publication_and_no_labels_in_stubs(self):
        rounds=json.loads((OUT/'pinned_rounds.json').read_text())
        for r in rounds:
            self.assertLess(dt.datetime.fromisoformat(r['commit_timestamp'].replace('Z','+00:00')),dt.datetime.fromisoformat(r['information_cutoff_utc']))
            for q in r['questions']:
                self.assertNotIn('resolved_to',q)
                self.assertNotIn('resolution_date',q)
        for r in map(json.loads,(OUT/'checkpoint_research_stubs.jsonl').read_text().splitlines()):
            self.assertFalse(r['generation_allowed'])
            self.assertFalse(r['evidence_packet_complete'])
            self.assertNotIn('provider_label',r)

    def test_direct_candidates_are_new_and_unapproved(self):
        inventory={r['event_key'] for r in map(json.loads,(ROOT/'training_data/event_inventory.jsonl').read_text().splitlines())}
        rows=json.loads((OUT/'direct_platform_candidates_DO_NOT_PROMPT.json').read_text())['candidates']
        self.assertEqual(len({r['family'] for r in rows}),len(rows))
        for r in rows:
            self.assertNotIn(r['event_key'],inventory)
            self.assertIn(r['platform_label'],[0.,1.])
            self.assertTrue(r['forecast_input_forbidden'])
            self.assertFalse(r['generation_allowed'])
