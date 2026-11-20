import copy,json,math,unittest
from pathlib import Path
from audit_lifecycle_release import digest,initial_input,frozen_input,probability,verify_review,verify_teacher,event_fingerprint
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'training_data/lifecycle_v3'
class ReleaseGateTests(unittest.TestCase):
 def test_same_document_aliases_and_existing_dependencies_share_weight_cap(self):
  from build_lifecycle_dataset import bind_document_groups
  sources=[dict(url='https://a.example/report',independence_group='wire-report'),dict(url='https://a.example/report/'),dict(url='https://b.example/reprint',independence_group='wire-report')]
  bind_document_groups(sources)
  self.assertEqual(len({r['independence_group'] for r in sources}),1)
 def test_constructed_baseline_must_identify_probability_as_model_synthesis(self):
  from audit_lifecycle_release import verify_constructed_baseline,consensus_agent_input
  record=dict(input_sha256=digest(consensus_agent_input(self.packet)),baseline_type='ai_synthesized_from_published_analysis',model_provenance=self.teacher['model_provenance'],output=dict(probability=0.6,is_observed_human_probability=False,limitations='Published views contain no numerical forecasts.',reasons=[dict(source_id=s,evidence='Published qualitative argument.',effect='Affects assessment.') for s in ['E1','P1']]))
  record['semantic_review']=dict(status='approved',output_sha256=digest(record['output']),reviewer='fixture',rationale='Fixture only.')
  self.assertEqual(verify_constructed_baseline(record,self.packet),[])
  record['output']['is_observed_human_probability']=True
  self.assertIn('constructed_baseline_must_not_claim_observed_consensus',verify_constructed_baseline(record,self.packet))
 def setUp(self):
  self.packet=dict(event_key='fixture',question='Will the event occur?',resolution_criteria='YES if it occurs before deadline.',information_cutoff_utc='2026-05-12T00:00:00+00:00',reviewed_factual_notes=[dict(source_id='F1',summary='A filed proposal'),dict(source_id='F2',summary='A scheduled hearing')],expert_opinions=[dict(source_id='E1')],public_or_stakeholder_opinions=[dict(source_id='P1')])
  self.teacher=dict(input_sha256=digest(frozen_input(self.packet)),initial_input_sha256=digest(initial_input(self.packet)),model_provenance=dict(model_version='fixed-v1',supporting_url='https://vendor.example/model-card',verified_knowledge_no_later_than_utc='2026-03-01T00:00:00+00:00'),observed_consensus_probability=0.6,initial_estimate=dict(probability=0.5,reasons=[dict(source_id='F1',evidence='The proposal is filed.',effect='Passage is possible.')]),corrected_estimate=dict(probability=0.6,consensus_probability_used=0.6,reasons=[dict(source_id='E1',evidence='The analyst cites remaining steps.',effect='Uncertainty remains.')]))
  self.teacher['semantic_review']=dict(status='approved',reviewer='test fixture',rationale='Fixture verifies transport validation only.',target_sha256=digest({k:self.teacher[k] for k in ['initial_estimate','corrected_estimate']}))
 def test_valid_teacher_structure_is_not_automatically_a_released_dataset(self):
  self.assertEqual(verify_teacher(self.teacher,self.packet),[])
  release=json.loads((OUT/'RELEASE_READINESS.json').read_text());self.assertFalse(release['release_ready']);self.assertEqual(release['required_release_events'],100)
 def test_boolean_and_nonfinite_probabilities_are_rejected(self):
  for x in [True,False,float('nan'),float('inf'),-0.01,1.01,None]:self.assertFalse(probability(x))
 def test_initial_estimate_cannot_cite_experts_hidden_from_it(self):
  self.teacher['initial_estimate']['reasons'][0]['source_id']='E1';self.assertIn('initial_unsupported_reason',verify_teacher(self.teacher,self.packet))
 def test_changed_target_requires_new_semantic_review(self):
  self.teacher['corrected_estimate']['probability']=0.7;self.assertIn('teacher_semantic_review_unbound_or_missing',verify_teacher(self.teacher,self.packet))
 def test_later_model_knowledge_is_rejected(self):
  self.teacher['model_provenance']['verified_knowledge_no_later_than_utc']='2026-06-01T00:00:00+00:00';self.assertIn('teacher_knowledge_after_checkpoint',verify_teacher(self.teacher,self.packet))
 def test_changed_sources_invalidate_old_teacher(self):
  self.packet['reviewed_factual_notes'][0]['summary']='A revised source summary';issues=verify_teacher(self.teacher,self.packet);self.assertIn('teacher_input_changed_or_unbound',issues);self.assertIn('initial_blinded_input_unbound',issues)
 def test_initial_payload_omits_experts_and_consensus(self):
  self.assertNotIn('expert_opinions',initial_input(self.packet));self.assertNotIn('public_or_stakeholder_opinions',initial_input(self.packet))
 def test_article_url_cannot_leak_analyst_prediction_to_blinded_initial_arm(self):
  self.packet['reviewed_factual_notes'][0]['url']='https://example.org/court-appears-ready-to-overturn-law'
  self.packet['reviewed_factual_notes'][0]['archive_url']='https://archive.example/court-appears-ready-to-overturn-law'
  payload=initial_input(self.packet)
  self.assertNotIn('appears-ready',json.dumps(payload));self.assertIn('A filed proposal',json.dumps(payload))
 def test_consensus_baseline_cannot_be_silently_substituted(self):
  self.teacher['corrected_estimate']['consensus_probability_used']=0.9;self.assertIn('teacher_consensus_baseline_mismatch',verify_teacher(self.teacher,self.packet))
 def test_unknown_source_and_stale_review_cannot_approve_event(self):
  review=dict(event_fingerprint='abc',reviewer='fixture',rationale='An explicit review of the exact evidence and scope.',supporting_source_ids=['unknown'],status='approved')
  self.assertFalse(verify_review(review,'abc',{'F1'}));review['supporting_source_ids']=['F1'];self.assertFalse(verify_review(review,'changed',{'F1'}));self.assertTrue(verify_review(review,'abc',{'F1'}))
 def test_archive_recovery_matches_exact_old_hash(self):
  import hashlib
  records=json.loads((OUT/'archive_payload_repairs_DO_NOT_PROMPT.json').read_text())
  for r in records:
   self.assertEqual(hashlib.sha256((ROOT/r['payload_file']).read_bytes()).hexdigest(),r['payload_sha256']);self.assertNotEqual(r['legacy_file_sha256_observed'],r['payload_sha256'])
 def test_related_article_cards_do_not_hide_real_main_content(self):
  from extract_lifecycle_reading_aids import html_reading
  html='<article>'+('Unrelated story card. '*30)+'</article><div><h1>Current fiscal proposal</h1><p>The specific amendment links spending to approved plans.</p></div>'
  focused,full=html_reading(html);self.assertIn('specific amendment',focused)
 def test_current_sources_are_provenance_checked(self):
  checks=json.loads((OUT/'release_source_integrity_DO_NOT_PROMPT.json').read_text());self.assertGreater(len(checks),200);self.assertFalse([r for r in checks if r['issues']])
if __name__=='__main__':unittest.main()
