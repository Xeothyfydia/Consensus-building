import copy
import json
from pathlib import Path
import tempfile
import unittest
from verify_simple_forecasting_events import BASE, OUT, ROOT, check_source, read_source, validate_review, rows, native_outcome

class IndividualEventVerificationTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.reviews=json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text())
  cls.inputs={r['event_key']:r for r in rows(BASE/'event_inputs.jsonl')}
  cls.audits={r['event_key']:r for r in rows(BASE/'provenance_and_labels_DO_NOT_PROMPT.jsonl')}
 def test_first_event_is_source_verified(self):
  r=next(r for r in self.reviews if r['event_key']=='metaculus:24819')
  self.assertTrue(validate_review(r,self.inputs[r['event_key']],self.audits[r['event_key']]))
 def test_changed_input_or_label_invalidates_review(self):
  r=copy.deepcopy(self.reviews[0]);key=r['event_key']
  inp=copy.deepcopy(self.inputs[key]);inp['crowd_probability']=.1234
  with self.assertRaisesRegex(ValueError,'different input'):validate_review(r,inp,self.audits[key])
  r['label']=1-r['label']
  with self.assertRaisesRegex(ValueError,'label disagreement'):validate_review(r,self.inputs[key],self.audits[key])
 def test_unreviewed_background_cannot_be_injected(self):
  r=copy.deepcopy(self.reviews[0]);key=r['event_key'];r['verified_background']+=' Future resolution was Yes.'
  with self.assertRaisesRegex(ValueError,'reviewed supported claims'):validate_review(r,self.inputs[key],self.audits[key])
 def test_post_forecast_background_is_rejected(self):
  p=self.reviews[0]['background_sources'][0]
  with self.assertRaises(ValueError):check_source(p,'2020-01-01T00:00:00Z')
 def test_portuguese_revision_language_and_cutoff_are_bound(self):
  source=next(s for r in self.reviews for s in r['background_sources'] if s.get('wiki_language')=='pt')
  self.assertTrue(check_source(source,'2026-09-01T00:00:00Z'))
  wrong_language=copy.deepcopy(source);wrong_language['wiki_language']='en'
  with self.assertRaisesRegex(ValueError,'language mismatch'):check_source(wrong_language,'2026-09-01T00:00:00Z')
  with self.assertRaisesRegex(ValueError,'not before forecast'):check_source(source,'2025-01-01T00:00:00Z')
 def test_later_haiti_page_title_does_not_enter_forecast(self):
  row=next(r for r in rows(OUT/'event_inputs.jsonl') if r['event_key']=='metaculus:43496')
  self.assertNotIn('wiki_title',json.dumps(row))
  self.assertNotIn('2027 Haitian general election',json.dumps(row))
  self.assertTrue(all('oldid=' in s['url'] for s in row['background_sources']))
 def test_french_blocker_history_is_bound_and_not_exported(self):
  key='polymarket:0x4a8be083c607742c3ab1493d01075009865f5fc8cfbb0563370a8f0bea8cae74'
  record=next(r for r in json.loads((OUT/'blocked_events_DO_NOT_PROMPT.json').read_text()) if r['event_key']==key)
  source=record['additional_pre_forecast_chronology_evidence'][0]
  self.assertEqual(source['wiki_language'],'fr')
  self.assertTrue(check_source(source,self.inputs[key]['forecast_as_of_utc']))
  spoof=copy.deepcopy(source);spoof['wiki_language']='en'
  with self.assertRaisesRegex(ValueError,'language mismatch'):check_source(spoof,self.inputs[key]['forecast_as_of_utc'])
  self.assertNotIn(key,{r['event_key'] for r in rows(OUT/'event_inputs.jsonl')})
 def test_iaea_background_not_available_at_earlier_document_date(self):
  review=next(r for r in self.reviews if r['event_key']=='metaculus:44230')
  source=review['background_sources'][0]
  self.assertEqual(source['publication_date_quote'],'Derestricted 10 June 2026')
  with self.assertRaisesRegex(ValueError,'not before forecast'):check_source(source,'2026-06-05T00:00:00Z')
  self.assertTrue(check_source(source,'2026-07-19T00:05:55+00:00'))
 def test_source_corruption_and_missing_quotes_rejected(self):
  p=copy.deepcopy(self.reviews[0]['background_sources'][0]);p['payload_sha256']='0'*64
  with self.assertRaisesRegex(ValueError,'byte hash'):read_source(p)
  p=copy.deepcopy(self.reviews[0]['background_sources'][0]);p['support_quotes']=['This statement does not occur in the treaty source.']
  with self.assertRaisesRegex(ValueError,'quotation missing'):check_source(p)
 def test_git_source_cannot_be_backdated_or_repointed(self):
  p=next(s for r in self.reviews for s in r['background_sources'] if s['availability_kind']=='pinned_git_snapshot')
  bad=copy.deepcopy(p);bad['source_url']=bad['source_url'].replace(bad['commit_sha'],'main')
  with self.assertRaisesRegex(ValueError,'not pinned'):check_source(bad,'2026-09-01T00:00:00Z')
  with self.assertRaisesRegex(ValueError,'not before forecast'):check_source(p,'2026-01-01T00:00:00Z')
 def test_verified_exports_have_no_outcome_input_leakage(self):
  exports=[];families=[]
  forbidden={'label','outcome','outcome_sources','outcome_explanation','provider_resolution_date','forecast_stop_exclusive_utc'}
  for fold in ('train','validation','test'):
   rs=rows(OUT/(fold+'.jsonl'));exports+=rs;families.append({r['family'] for r in rs})
   for r in rs:
    self.assertFalse(forbidden&r['input'].keys())
    self.assertEqual(r['input']['crowd_probability'],self.inputs[r['event_key']]['crowd_probability'])
    self.assertFalse(any(s['source_id'].startswith('outcome-') for s in r['input']['background_sources']))
  self.assertEqual(len(exports),len({r['event_key'] for r in exports}))
  self.assertEqual({r['event_key'] for r in exports},{r['event_key'] for r in self.reviews})
  for i,a in enumerate(families):
   for b in families[i+1:]:self.assertFalse(a&b)
 def test_native_label_mismatch_is_rejected(self):
  r=copy.deepcopy(next(r for r in self.reviews if r.get('label_evidence_kind')=='native_platform_settlement'))
  r['label']=1-r['label']
  with self.assertRaisesRegex(ValueError,'disagrees with dataset'):native_outcome(r)
 def test_unknown_evidence_grade_cannot_skip_native_checks(self):
  r=copy.deepcopy(next(r for r in self.reviews if r.get('label_evidence_kind')=='native_platform_settlement'))
  r['label_evidence_kind']='native_platform_settlemant'
  key=r['event_key']
  with self.assertRaisesRegex(ValueError,'Unsupported label evidence kind'):validate_review(r,self.inputs[key],self.audits[key])
 def test_reporting_grade_requires_permitted_sources_and_corroboration(self):
  r=copy.deepcopy(next(r for r in self.reviews if r.get('label_evidence_kind')=='credible_reporting'))
  key=r['event_key']
  self.assertTrue(validate_review(r,self.inputs[key],self.audits[key]))
  r['outcome_sources']=r['outcome_sources'][:1]
  with self.assertRaisesRegex(ValueError,'two distinct publisher hosts'):validate_review(r,self.inputs[key],self.audits[key])
  native=copy.deepcopy(next(r for r in self.reviews if r.get('label_evidence_kind')=='native_platform_settlement' and 'credible sources' not in self.inputs[r['event_key']]['resolution_criteria'].lower()))
  native['label_evidence_kind']='credible_reporting';key=native['event_key']
  with self.assertRaisesRegex(ValueError,'do not explicitly permit'):validate_review(native,self.inputs[key],self.audits[key])
 def test_hybrid_primary_and_native_evidence_both_validate(self):
  hybrid=[r for r in self.reviews if r.get('label_evidence_kind')=='primary_document_and_native_settlement']
  self.assertGreaterEqual(len(hybrid),2)
  for review in hybrid:
   key=review['event_key']
   self.assertTrue(validate_review(review,self.inputs[key],self.audits[key]))
   self.assertEqual(native_outcome(review,self.inputs[key]['forecast_as_of_utc']),review['label'])
   bad=copy.deepcopy(review);bad['label']=1-bad['label']
   with self.assertRaisesRegex(ValueError,'disagrees with dataset'):native_outcome(bad)
   bad['outcome_sources']=[x for x in review['outcome_sources'] if not x['source_url'].startswith('https://api.elections.kalshi.com/')]
   with self.assertRaisesRegex(ValueError,'disagrees with dataset'):native_outcome(bad)
   with self.assertRaisesRegex(ValueError,'not after forecast'):native_outcome(review,'2026-11-20T00:00:00Z')
 def test_unresolved_market_price_is_not_an_outcome(self):
  from verify_simple_forecasting_events import digest
  r=copy.deepcopy(next(r for r in self.reviews if r['event_key'].startswith('polymarket:') and r.get('label_evidence_kind')=='native_platform_settlement'))
  source=r['outcome_sources'][0];doc=json.loads((ROOT/source['payload_file']).read_text())
  doc[0]['umaResolutionStatus']='proposed'
  with tempfile.TemporaryDirectory(dir=ROOT/'work') as d:
   p=Path(d)/'unresolved.json';p.write_text(json.dumps(doc));source['payload_file']=str(p.relative_to(ROOT));source['payload_sha256']=digest(p.read_bytes())
   with self.assertRaisesRegex(ValueError,'not resolved'):native_outcome(r)
 def test_calendar_erratum_cannot_change_other_conditions(self):
  r=copy.deepcopy(next(r for r in self.reviews if r.get('criteria_erratum')));key=r['event_key']
  r['criteria_erratum']['corrected_resolution_criteria']+=' The opposite party also counts.'
  with self.assertRaisesRegex(ValueError,'exceeds the reviewed date typo'):validate_review(r,self.inputs[key],self.audits[key])
 def test_historical_wiki_revision_is_pinned_and_predates_forecast(self):
  source=next(s for r in self.reviews for s in r['background_sources'] if s['availability_kind']=='pinned_wiki_revision')
  with self.assertRaisesRegex(ValueError,'not before forecast'):check_source(source,'2026-04-01T00:00:00Z')
  bad=copy.deepcopy(source);bad['wiki_revision_id']+=1
  with self.assertRaisesRegex(ValueError,'identity mismatch'):check_source(bad,'2026-05-01T00:00:00Z')
 def test_cdx_archive_bytes_identity_and_timing_are_bound(self):
  source=next(s for r in self.reviews for s in r['background_sources'] if s['availability_kind']=='cdx_bound_capture')
  self.assertTrue(check_source(source,'2026-09-27T00:00:00Z'))
  bad=copy.deepcopy(source);bad['capture_timestamp']='20260925233602'
  with self.assertRaisesRegex(ValueError,'CDX capture identity'):check_source(bad,'2026-09-27T00:00:00Z')
  bad=copy.deepcopy(source);bad['replay_final_url']=source['source_url']
  with self.assertRaisesRegex(ValueError,'redirected or mismatched'):check_source(bad,'2026-09-27T00:00:00Z')
  bad=copy.deepcopy(source);bad['cdx_payload_sha256']='0'*64
  with self.assertRaisesRegex(ValueError,'CDX metadata hash'):check_source(bad,'2026-09-27T00:00:00Z')
  with self.assertRaisesRegex(ValueError,'not before forecast'):check_source(source,'2026-09-26T00:00:00Z')
 def test_quebec_erratum_cannot_change_target_or_drop_evidence(self):
  r=copy.deepcopy(next(r for r in self.reviews if r.get('criteria_erratum',{}).get('kind')=='quebec_2026_descriptive_chamber_size'));key=r['event_key']
  self.assertTrue(validate_review(r,self.inputs[key],self.audits[key]))
  bad=copy.deepcopy(r);bad['criteria_erratum']['corrected_resolution_criteria']+=' The largest coalition also counts.'
  with self.assertRaisesRegex(ValueError,'exceeds reviewed Quebec'):validate_review(bad,self.inputs[key],self.audits[key])
  bad=copy.deepcopy(r);bad['criteria_erratum']['supporting_sources']=bad['criteria_erratum']['supporting_sources'][:1]
  with self.assertRaisesRegex(ValueError,'requires primary and pinned'):validate_review(bad,self.inputs[key],self.audits[key])
 def test_native_name_and_deadline_mappings_remain_narrow(self):
  from verify_diverse_elections import exact_native
  keys=['polymarket:0x71ee9c148f0e2b386ba959aca5954c5e6c428695bf1a5fca0af9194f40487758','polymarket:0xf9c12aa09c5317d1cf8d26d0dc100a69ecf70e5132e81ef078d5336f63923b5e']
  for key in keys:
   original=self.inputs[key]
   source,market=exact_native(original)
   self.assertEqual(market['conditionId'],key.split(':',1)[1])
   bad=copy.deepcopy(original);bad['question']+=' or another event?'
   with self.assertRaisesRegex(ValueError,'Question mismatch'):exact_native(bad)
   bad=copy.deepcopy(original);bad['resolution_criteria']+=' An unrelated agreement also counts.'
   with self.assertRaisesRegex(ValueError,'criteria differ'):exact_native(bad)
 def test_manifold_requires_explicit_resolution_identity_and_later_timestamp(self):
  from verify_simple_forecasting_events import digest
  review=next(r for r in self.reviews if r['event_key']=='manifold:UynZghygcA')
  self.assertEqual(native_outcome(review,self.inputs[review['event_key']]['forecast_as_of_utc']),0)
  source=review['outcome_sources'][0];original=json.loads((ROOT/source['payload_file']).read_bytes())
  for patch in [dict(isResolved=False),dict(resolution='MKT'),dict(outcomeType='MULTIPLE_CHOICE'),dict(id='different-market'),dict(resolutionTime=1)]:
   bad=copy.deepcopy(review);changed=dict(original,**patch)
   with tempfile.TemporaryDirectory(dir=ROOT/'work') as d:
    path=Path(d)/'market.json';path.write_text(json.dumps(changed))
    bad['outcome_sources'][0]['payload_file']=str(path.relative_to(ROOT));bad['outcome_sources'][0]['payload_sha256']=digest(path.read_bytes())
    with self.assertRaises(ValueError):native_outcome(bad,self.inputs[review['event_key']]['forecast_as_of_utc'])
 def test_temporal_exclusions_cannot_enter_training_or_be_backdated(self):
  from verify_simple_forecasting_events import validate_exclusion
  exclusions=json.loads((OUT/'excluded_events_DO_NOT_PROMPT.json').read_text())
  self.assertTrue(exclusions)
  approved={r['event_key'] for r in rows(OUT/'event_inputs.jsonl')}
  pending={r['event_key'] for r in rows(OUT/'pending_events_REVIEW_ONLY.jsonl')}
  for record in exclusions:
   key=record['event_key'];self.assertNotIn(key,approved);self.assertNotIn(key,pending)
   self.assertTrue(validate_exclusion(record,self.inputs[key]))
   if record['status']!='excluded_temporal_leakage':continue
   bad=copy.deepcopy(record);bad['outcome_publicly_known_by_utc']=self.inputs[key]['forecast_as_of_utc']
   with self.assertRaisesRegex(ValueError,'not known before forecast'):validate_exclusion(bad,self.inputs[key])
   bad=copy.deepcopy(record);bad['outcome_publicly_known_by_utc']='2020-01-01T00:00:00Z'
   with self.assertRaisesRegex(ValueError,'postdates claimed'):validate_exclusion(bad,self.inputs[key])
 def test_blocked_event_cannot_be_readmitted_from_a_prior_review(self):
  from unittest.mock import patch
  reviews=json.loads((OUT/'event_reviews_DO_NOT_PROMPT.json').read_text())
  record=next(r for r in reviews if r['event_key']=='polymarket:0x50f740162f52bcef8c8035e5b175c7ad6f5230b7ffbed4cbd5733ff93fc91168')
  key=record['event_key']
  original_read=Path.read_text
  def read(path,*args,**kwargs):
   if path==OUT/'blocked_events_DO_NOT_PROMPT.json':
    return json.dumps([dict(event_key=key,status='blocked_temporal_contract_window_conflict')])
   return original_read(path,*args,**kwargs)
  with patch.object(Path,'read_text',read):
   with self.assertRaisesRegex(ValueError,'Unresolved blocked review'):
    validate_review(record,self.inputs[key],self.audits[key])
 def test_undefined_horizon_exclusion_cannot_apply_to_an_unreviewed_question(self):
  from verify_simple_forecasting_events import validate_exclusion,fingerprint,digest
  exclusions=json.loads((OUT/'excluded_events_DO_NOT_PROMPT.json').read_text())
  record=next(r for r in exclusions if r['status']=='excluded_undefined_resolution_horizon')
  self.assertTrue(validate_exclusion(record,self.inputs[record['event_key']]))
  other=self.inputs['manifold:UynZghygcA'];bad=copy.deepcopy(record)
  bad.update(event_key=other['event_key'],input_sha256=fingerprint(other),criteria_sha256=digest(other['resolution_criteria'].encode()))
  with self.assertRaisesRegex(ValueError,'not reviewed for this question'):validate_exclusion(bad,other)
 def test_candidate_exports_are_not_active_training(self):
  registry=json.loads((ROOT/'training_data/ACTIVE_CORPUS.json').read_text())
  self.assertEqual(registry['active_dataset']['directory'],'simple_forecasting_v1/verification')
  self.assertIn('/verification/',registry['active_dataset']['approved_export'])
  status=json.loads((OUT/'STATUS.json').read_text())
  self.assertEqual(status['verified_ready_questions']+status['excluded_questions']+status['pending_questions'],373)
  self.assertTrue(status['training_paused']);self.assertFalse(status['training_started']);self.assertEqual(status['failed_reviews'],0)
  base=json.loads((BASE/'STATUS.json').read_text());self.assertFalse(base['training_data_ready'])

if __name__=='__main__':unittest.main()
