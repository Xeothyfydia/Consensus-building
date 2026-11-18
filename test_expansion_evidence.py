import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import assemble_expansion_packets as assembly
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'training_data/expansion'

class EvidenceTests(unittest.TestCase):
 def test_every_packet_source_precedes_its_cutoff(self):
  packets=list(map(json.loads,(OUT/'evidence_packets_REVIEW_ONLY.jsonl').read_text().splitlines()))
  self.assertEqual(len(packets),101)
  self.assertEqual(len({p['event_key'] for p in packets}),36)
  for p in packets:
   self.assertFalse(p['generation_allowed']);self.assertFalse(p['training_ready'])
   for s in p['factual_evidence']+p['published_analyst_arguments']+p['public_commentary']:
    self.assertLess(s['capture_timestamp'],assembly.stamp(p['information_cutoff_utc']))
    self.assertFalse(s['training_approved'])

 def test_labels_and_unverified_numeric_forecast_are_absent(self):
  for p in map(json.loads,(OUT/'evidence_packets_REVIEW_ONLY.jsonl').read_text().splitlines()):
   text=json.dumps(p)
   for key in ['resolved_to','provider_outcome','platform_label','numeric_forecast_review']:
    self.assertNotIn('"'+key+'"',text)
   self.assertIsNone(p['dated_crowd_proxy']['expert_consensus_probability'])
   for s in p['published_analyst_arguments']:
    self.assertIsNone(s['reported_exact_target_probability'])
    if 'peterwildeford.com' in s['original_url']:
     self.assertNotIn('4%',json.dumps(s))

 def test_reviews_are_bound_to_downloaded_bytes(self):
  q=json.loads((OUT/'source_review_queue.json').read_text())
  for spec in json.loads((OUT/'source_review_specs.json').read_text()):
   r=next(r for r in q if r['url']==spec['url'] and r['payload_sha256']==spec['reviewed_payload_sha256'])
   self.assertEqual(assembly.verify_review(spec,r),[])

 def test_changed_capture_or_payload_is_rejected(self):
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);(root/'payload').write_bytes(b'original');(root/'text').write_text('verified body')
   spec={'reviewed_payload_sha256':hashlib.sha256(b'original').hexdigest(),'reviewed_capture_timestamp':'20260101000000','locators':['verified body']}
   record={'payload_file':'payload','extracted_file':'text','capture_timestamp':'20260101000000'}
   with patch.object(assembly,'ROOT',root):
    self.assertEqual(assembly.verify_review(spec,record),[])
    changed=copy.deepcopy(record);changed['capture_timestamp']='20260201000000'
    self.assertIn('capture mismatch',assembly.verify_review(spec,changed))
    (root/'payload').write_bytes(b'changed')
    self.assertIn('payload hash mismatch',assembly.verify_review(spec,record))

 def test_polls_and_source_dependence_are_explicit(self):
  rs=list(map(json.loads,(OUT/'reviewed_evidence.jsonl').read_text().splitlines()))
  ipsos=next(r for r in rs if r['independence_group']=='ipsos.com')
  self.assertTrue(any('not probabilities' in s for s in ipsos['limitations']))
  csis=[r for r in rs if r['independence_group']=='csis.org']
  self.assertGreater(len(csis),1)
  self.assertTrue(all(r['independence_group']=='csis.org' for r in csis))

 def test_target_quarantines_remain_disabled(self):
  rows=list(map(json.loads,(OUT/'evidence_packets_REVIEW_ONLY.jsonl').read_text().splitlines()))
  for key in ['kalshi:KXBULGARIAPRES-26NOV15-IYOT','kalshi:KXFLPROPERTYTAX-26NOV03','kalshi:KXBOLOJANOUT-26JUL-OCT01']:
   matches=[r for r in rows if r['event_key']==key];self.assertTrue(matches)
   self.assertTrue(all(r['target_quarantine'] and not r['generation_allowed'] for r in matches))
