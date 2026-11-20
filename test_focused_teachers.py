import copy,datetime as dt,json,unittest
from pathlib import Path
from audit_lifecycle_release import digest,event_fingerprint,initial_input
from build_lifecycle_dataset import applicable_sources,time
from generate_focused_teachers import CAP_USD,reservation,reserve,validate_output

ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/lifecycle_v3'
class FocusedTeacherTests(unittest.TestCase):
 def test_curator_cannot_change_a_generated_probability_to_fit_the_outcome(self):
  from curate_focused_targets import check_binding,proposal_outputs
  d=json.loads((OUT/'target_curation_decisions_DO_NOT_PROMPT.json').read_text())[0];t=next(r for r in json.loads((OUT/'lifecycle_teacher_reviews_DO_NOT_PROMPT.json').read_text()) if r['checkpoint_id']==d['checkpoint_id']);b=next(r for r in json.loads((OUT/'constructed_baseline_reviews_DO_NOT_PROMPT.json').read_text()) if r['checkpoint_id']==d['checkpoint_id']);p=next(json.loads(s) for s in (OUT/'checkpoint_packets_REVIEW_ONLY.jsonl').read_text().splitlines() if json.loads(s)['checkpoint_id']==d['checkpoint_id']);raw=proposal_outputs(t,b)
  check_binding(d,p,raw,t['model_provenance']);bad=copy.deepcopy(d);bad['initial']['probability']=0.123456
  with self.assertRaisesRegex(ValueError,'preserve generated'):check_binding(bad,p,raw,t['model_provenance'])
  bad=copy.deepcopy(d);bad['corrected']['probability']=0.123456
  with self.assertRaisesRegex(ValueError,'Unsupported curator'):check_binding(bad,p,raw,t['model_provenance'])
 def test_final_targets_keep_raw_inputs_and_explicit_editorial_provenance(self):
  rows=[json.loads(s) for s in (OUT/'approved_training_export.jsonl').read_text().splitlines()]
  self.assertEqual(len(rows),10)
  for r in rows:
   self.assertEqual(r['correction_input']['independent_ai_estimate'],r['raw_model_outputs']['initial'])
   self.assertEqual(r['correction_input']['source_based_baseline'],r['raw_model_outputs']['baseline'])
   self.assertIn('curat',r['target_origin']);self.assertIn('not original/private',r['rationale_origin'])
   self.assertEqual(r['corrected_target']['probability'],r['baseline']['probability'])
 def test_generation_traces_match_all_final_raw_proposals(self):
  from curate_focused_targets import verify_generation_trace
  for t in json.loads((OUT/'lifecycle_teacher_reviews_DO_NOT_PROMPT.json').read_text()):verify_generation_trace(t,t['raw_model_outputs'])
 def setUp(self):
  self.p=dict(question='Will the event happen?',resolution_criteria='Yes on occurrence before the deadline.',information_cutoff_utc='2026-05-23T00:00:00+00:00',reviewed_factual_notes=[dict(source_id='F',summary='A proposal is pending.',capture_timestamp='20260501000000')],expert_opinions=[dict(source_id='E')],public_or_stakeholder_opinions=[dict(source_id='P')])
 def test_cap_rejection_does_not_mutate_the_durable_ledger(self):
  ledger=[dict(charged_or_reserved_usd=CAP_USD-0.001)];before=copy.deepcopy(ledger)
  with self.assertRaises(RuntimeError):reserve(ledger,0.002)
  self.assertEqual(ledger,before)
  for amount in [float('inf'),float('nan'),-1]:
   with self.assertRaises(RuntimeError):reserve(ledger,amount)
 def test_utf8_reservation_covers_text_bytes_and_output_ceiling(self):
  config=dict(input_price_ceiling_per_million=0.2,output_price_ceiling_per_million=0.3)
  self.assertGreater(reservation([dict(content='你好')],config),reservation([dict(content='hi')],config))
 def test_blinded_input_excludes_curator_hints_as_well_as_urls(self):
  self.p['reviewed_factual_notes'][0].update(url='https://example.org/appears-ready-to-overturn',limits='A later June offer will exist.')
  text=json.dumps(initial_input(self.p));self.assertNotIn('appears-ready',text);self.assertNotIn('later June',text)
 def test_initial_estimate_cannot_cite_unseen_expert(self):
  out=dict(probability=0.5,reasons=[dict(source_id='E',evidence='An opinion.',effect='Own inference.')])
  self.assertTrue(validate_output('initial',out,self.p))
 def test_baseline_is_explicit_synthesis_with_distinct_attributed_sources(self):
  out=dict(probability=0.5,is_observed_human_probability=False,limitations='No observed odds in the packet.',reasons=[dict(source_id=k,evidence='Published qualitative view.',effect='Own inference.') for k in ['E','P']])
  self.assertEqual(validate_output('baseline',out,self.p),[])
  out['is_observed_human_probability']=True;self.assertTrue(validate_output('baseline',out,self.p))
 def test_correction_must_use_the_supplied_baseline(self):
  out=dict(probability=0.55,consensus_probability_used=0.7,reasons=[dict(source_id='F',evidence='A proposal.',effect='Own inference.')])
  self.assertTrue(validate_output('corrected',out,self.p,dict(probability=0.5)))
 def test_supersession_only_applies_after_update_capture(self):
  sources=[dict(source_id='old'),dict(source_id='current')];rules=[dict(capture_timestamp='20260619160103',superseded_source_ids=['old'])]
  cutoff=time('2026-06-19T16:01:03+00:00');self.assertEqual(applicable_sources(sources,cutoff,rules),sources)
  self.assertEqual(applicable_sources(sources,cutoff+dt.timedelta(seconds=1),rules),[dict(source_id='current')])
 def test_changed_reviewed_summary_invalidates_event_coverage_review(self):
  h=next(json.loads(s) for s in (OUT/'event_histories_DO_NOT_PROMPT.jsonl').read_text().splitlines() if 'f4e752d2' in s)
  q=next(json.loads(s) for s in (OUT/'active_questions_REVIEW_ONLY.jsonl').read_text().splitlines() if json.loads(s)['event_key']==h['event_key'])
  old=event_fingerprint(h,q);h['reviewed_evidence_timeline'][0]['summary']='Changed factual claim.';self.assertNotEqual(old,event_fingerprint(h,q))

if __name__=='__main__':unittest.main()
