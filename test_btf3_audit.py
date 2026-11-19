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
    self.assertFalse({'resolution','resolution_explanation','sota_forecast_probability','dataset_overview','adjudicated_label','provider_label','supporting_sources'}&value.keys())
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
  for prefix in ['f7aa0547','cce974e6','98ece8d0','d22bd1f1','df373a42','e7bc952c','b941b355','d8d1e6cc']:
   p=next(p for p in ps if p['event_key'].startswith('btf3:'+prefix) and p['days_before_provider_checkpoint']==0)
   self.assertIn('already_decided_by_checkpoint_quarantined',p['blocking_reasons'])
  p=next(p for p in ps if p['event_key'].startswith('btf3:d22bd1f1') and p['days_before_provider_checkpoint']==0)
  self.assertIn('already_decided_by_checkpoint_quarantined',p['blocking_reasons'])
 def test_review_support_and_empty_approved_export(self):
  self.assertFalse((OUT/'approved_training_export.jsonl').read_text().strip())
  self.assertTrue(all(not r['errors'] for r in json.loads((OUT/'fact_review_audit.json').read_text())))
 def test_labels_checked_separately(self):
  rs=json.loads((OUT/'outcome_corroboration_DO_NOT_PROMPT.json').read_text())
  self.assertEqual(len(rs),3)
  self.assertTrue(all(r['forecast_input_forbidden'] and r['agrees_with_provider'] and not r['final_adjudication_complete'] for r in rs))

 def test_clean_export_excludes_known_timing_and_target_failures(self):
  packets=list(map(json.loads,(OUT/'nonquarantined_research_checkpoints.jsonl').read_text().splitlines()))
  self.assertEqual(len(packets),273)
  for p in packets:
   self.assertFalse(set(p['blocking_reasons']) & {'already_decided_by_checkpoint_quarantined','provisional_pre_checkpoint_decision_conflict','ambiguous_target_excluded','outcome_or_target_review_excluded'})
   self.assertFalse(p['training_ready']);self.assertFalse(p['model_test_allowed'])
 def test_recovered_price_is_dated_proxy_not_exact_consensus(self):
  proxies=json.loads((OUT/'verified_crowd_proxies.json').read_text());self.assertEqual(len(proxies),1)
  r=proxies[0];self.assertEqual(r['probability'],.53);self.assertEqual(r['capture_timestamp'],'20260503122302')
  self.assertFalse(r['exact_target_match']);self.assertFalse(r['expert_consensus'])
  ps=list(map(json.loads,(OUT/'checkpoint_packets_REVIEW_ONLY.jsonl').read_text().splitlines()))
  bank=[p for p in ps if p['event_key']==r['event_key']]
  self.assertEqual(sum(bool(p['dated_crowd_proxies_not_exact_consensus']) for p in bank),2)
  self.assertFalse(next(p for p in bank if p['days_before_provider_checkpoint']==14)['dated_crowd_proxies_not_exact_consensus'])
 def test_source_checked_labels_bound_to_exact_criteria(self):
  import hashlib
  es={p['event_key']:p for p in map(json.loads,(OUT/'selected_event_packets_REVIEW_ONLY.jsonl').read_text().splitlines())}
  reviews=json.loads((OUT/'court_label_adjudications_DO_NOT_PROMPT.json').read_text())+json.loads((OUT/'other_label_adjudications_DO_NOT_PROMPT.json').read_text())+json.loads((OUT/'extended_label_adjudications_DO_NOT_PROMPT.json').read_text())+json.loads((OUT/'round2_label_adjudications_DO_NOT_PROMPT.json').read_text())
  self.assertEqual(len(reviews),40)
  for r in reviews:
   self.assertTrue(r['forecast_input_forbidden']);self.assertTrue(r['agrees_with_provider'])
   self.assertEqual(r['criteria_sha256'],hashlib.sha256(es[r['event_key']]['resolution_criteria'].encode()).hexdigest())
 def test_browser_challenge_is_not_admitted_as_evidence(self):
  self.assertTrue(readability_issues('Radware Page Verifying your browser before proceeding... '+'x'*400))

 def test_disputed_and_unclear_targets_excluded_from_all_checkpoints(self):
  exclusions=json.loads((OUT/'outcome_review_exclusions.json').read_text())
  keys={r['event_key'] for r in exclusions}
  self.assertEqual(len(keys),4)
  packets=list(map(json.loads,(OUT/'checkpoint_packets_REVIEW_ONLY.jsonl').read_text().splitlines()))
  for p in packets:
   if p['event_key'] in keys:self.assertIn('outcome_or_target_review_excluded',p['blocking_reasons'])
  clean=list(map(json.loads,(OUT/'nonquarantined_research_checkpoints.jsonl').read_text().splitlines()))
  self.assertFalse(keys & {r['event_key'] for r in clean})
 def test_new_label_reviews_have_exact_cached_support(self):
  import hashlib
  sources=json.loads((OUT/'remaining_outcome_acquisition_DO_NOT_PROMPT.json').read_text())+json.loads((OUT/'followup_outcome_acquisition_DO_NOT_PROMPT.json').read_text())
  for r in json.loads((OUT/'extended_label_adjudications_DO_NOT_PROMPT.json').read_text()):
   source=next(s for s in sources if s.get('payload_sha256')==r['payload_sha256'] and s['event_key']==r['event_key'])
   self.assertEqual(hashlib.sha256((ROOT/r['payload_file']).read_bytes()).hexdigest(),r['payload_sha256'])
   body=' '.join((ROOT/source['reading_file']).read_text().split()).casefold()
   self.assertTrue(all(' '.join(x.split()).casefold() in body for x in r['support_locators']))
  reviews=json.loads((OUT/'outcome_source_reviews_DO_NOT_PROMPT.json').read_text())
  self.assertEqual(len(reviews),100)
  disputed=next(r for r in reviews if r['event_key'].startswith('btf3:9df9e8a6'))
  self.assertEqual(disputed['review_status'],'provider_label_disputed_pending_designated_source')

 def test_round2_adjudications_validate_each_supporting_source(self):
  import hashlib
  for r in json.loads((OUT/'round2_label_adjudications_DO_NOT_PROMPT.json').read_text()):
   self.assertTrue(r['forecast_input_forbidden'])
   for source in r['supporting_sources']:
    payload=(ROOT/source['payload_file']).read_bytes()
    self.assertEqual(hashlib.sha256(payload).hexdigest(),source['payload_sha256'])
    body=json.dumps(json.loads(payload),ensure_ascii=False) if source['support_format']=='decoded_json' else (ROOT/source['reading_file']).read_text()
    body=' '.join(body.split()).casefold()
    self.assertTrue(all(' '.join(x.split()).casefold() in body for x in source['support_locators']))
 def test_source_removals_have_event_specific_reviewed_replacements(self):
  ledger=json.loads((OUT/'evidence_coverage_by_event.json').read_text())
  affected=[r for r in ledger if r['excluded_source_versions_this_pass']]
  self.assertEqual(len(affected),16)
  for r in affected:
   self.assertTrue(r['new_reviewed_source_versions'])
   self.assertFalse(r['previously_reviewed_sources_no_longer_admitted'])
   self.assertFalse(r['training_ready'])
   for checkpoint in r['checkpoint_coverage']:
    self.assertFalse(checkpoint['curator_narrative_adequacy_certified'])
 def test_shared_report_arguments_are_dependence_capped(self):
  packets=list(map(json.loads,(OUT/'checkpoint_packets_REVIEW_ONLY.jsonl').read_text().splitlines()))
  for p in packets:
   totals={}
   for r in p['expert_opinions']+p['public_or_stakeholder_opinions']:
    totals[r['independence_group']]=totals.get(r['independence_group'],0)+r['argument_priority_weight']
   self.assertTrue(all(t<=3+1e-9 for t in totals.values()))
