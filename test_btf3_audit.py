import datetime as dt,gzip,json,unittest
from pathlib import Path
from btf3_payloads import decode_payload,readability_issues
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/btf3'
class BTF3AuditTests(unittest.TestCase):
 def test_gzip_payload_decode_and_plain_already_decoded(self):
  html=b'<html>'+b'usable article '*50+b'</html>'
  self.assertEqual(decode_payload(gzip.compress(html),'gzip'),html)
  self.assertEqual(decode_payload(html,'br'),html)
 def test_brotli_and_zstd_decode(self):
  try:import brotli,zstandard
  except ImportError:self.skipTest('Install requirements-btf3 for compressed-payload checks')
  html=b'<html>'+b'usable dated article '*50+b'</html>'
  self.assertEqual(decode_payload(brotli.compress(html),'br'),html)
  self.assertEqual(decode_payload(zstandard.ZstdCompressor().compress(html),'zstd'),html)
 def test_garbled_and_short_content_rejected(self):
  self.assertTrue(readability_issues('x'*300+'\ufffd'*100))
  self.assertTrue(readability_issues('menu only'))
  self.assertFalse(readability_issues('A readable archival article with useful context. '*30))
 def test_earlier_packets_do_not_receive_later_captures_or_overviews(self):
  packets=list(map(json.loads,(OUT/'checkpoint_packets_REVIEW_ONLY.jsonl').read_text().splitlines()))
  self.assertEqual(len(packets),300);self.assertEqual(len({x['event_key'] for x in packets}),100)
  excluded={(r['event_key'],r['payload_sha256']) for r in json.loads((OUT/'source_exclusions.json').read_text())}
  def visit(value):
   if isinstance(value,dict):
    self.assertFalse({'resolution','resolution_explanation','sota_forecast_probability','dataset_overview'}&value.keys())
    for v in value.values():visit(v)
   elif isinstance(value,list):
    for v in value:visit(v)
  for p in packets:
   visit(p);self.assertTrue(p['provider_overview_withheld']);self.assertFalse(p['training_ready']);self.assertFalse(p['model_test_allowed'])
   if p['days_before_provider_checkpoint']:self.assertIn('derived_checkpoint_target_and_premise_availability_not_verified',p['blocking_reasons'])
   cutoff=dt.datetime.fromisoformat(p['information_cutoff_utc'])
   for r in p['reviewed_factual_notes']+p['expert_opinions']+p['public_or_stakeholder_opinions']:
    t=dt.datetime.strptime(r['capture_timestamp'],'%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
    self.assertLess(t,cutoff);self.assertNotIn((p['event_key'],r['payload_sha256']),excluded)
 def test_known_settled_original_checkpoints_quarantined(self):
  ps=list(map(json.loads,(OUT/'checkpoint_packets_REVIEW_ONLY.jsonl').read_text().splitlines()))
  for prefix in ['f7aa0547','cce974e6','98ece8d0']:
   p=next(p for p in ps if p['event_key'].startswith('btf3:'+prefix) and p['days_before_provider_checkpoint']==0)
   self.assertIn('already_decided_by_checkpoint_quarantined',p['blocking_reasons'])
  p=next(p for p in ps if p['event_key'].startswith('btf3:d22bd1f1') and p['days_before_provider_checkpoint']==0)
  self.assertIn('provisional_pre_checkpoint_decision_conflict',p['blocking_reasons'])
 def test_review_support_and_empty_approved_export(self):
  self.assertFalse((OUT/'approved_training_export.jsonl').read_text().strip())
  self.assertTrue(all(not r['errors'] for r in json.loads((OUT/'fact_review_audit.json').read_text())))
 def test_labels_checked_separately(self):
  rs=json.loads((OUT/'outcome_corroboration_DO_NOT_PROMPT.json').read_text())
  self.assertEqual(len(rs),3)
  self.assertTrue(all(r['forecast_input_forbidden'] and r['agrees_with_provider'] and not r['final_adjudication_complete'] for r in rs))
