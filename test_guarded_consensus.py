import unittest
from guarded_consensus import need_research,validate_adjustment,registry_check,retrieve

class GuardedConsensusTests(unittest.TestCase):
    def proposal(self,**kw):
        return dict({'adjustment':0.02,'evidence_ids':['A1'],'new_information':True,'counterargument':'Existing precedent could still prevail.','reason':'The newly retrieved legal context supports a modest increase.'},**kw)
    def test_disagreement_gate(self):
        self.assertFalse(need_research(.70,.72));self.assertTrue(need_research(.35,.72));self.assertTrue(need_research(.62,.72))
    def test_own_forecast_cannot_be_human(self):
        with self.assertRaises(ValueError):registry_check([{'source_id':'M1','origin':'human_analyst','reported_probability':.35}])
    def test_model_cannot_cite_own_forecast_as_new_archived_evidence(self):
        with self.assertRaises(ValueError):validate_adjustment(self.proposal(evidence_ids=['M1']),.72,{'A1'},True)
    def test_without_evidence_keep_anchor(self):
        with self.assertRaises(ValueError):validate_adjustment(self.proposal(evidence_ids=[]),.72,set(),True)
        self.assertEqual(validate_adjustment(self.proposal(adjustment=0,evidence_ids=[],new_information=False),.72,set(),True)['final_probability'],.72)
    def test_small_disagreement_cannot_adjust(self):
        with self.assertRaises(ValueError):validate_adjustment(self.proposal(),.72,{'A1'},False)
    def test_large_change_and_nonfinite_rejected(self):
        for x in [.10,float('nan'),True]:
            with self.assertRaises(ValueError):validate_adjustment(self.proposal(adjustment=x),.72,{'A1'},True)
    def test_no_numeric_human_claims_in_free_text(self):
        with self.assertRaises(ValueError):validate_adjustment(self.proposal(reason='Analysts predicted 35 percent.'),.72,{'A1'},True)
    def test_registered_source_id_is_not_a_probability(self):
        result=validate_adjustment(self.proposal(reason="A1 supplies relevant legal context."),.72,{"A1"},True)
        self.assertAlmostEqual(result["final_probability"],.74)
    def test_undated_archive_is_excluded(self):
        self.assertEqual(retrieve(["government"],[{"source_id":"A1","reviewed":True,"text":"government"}],"20260510000000"),[])
    def test_archive_cutoff(self):
        pool=[{'source_id':'A1','reviewed':True,'capture_timestamp':'20260511000000','text':'government position changed'}]
        self.assertEqual(retrieve(['government position'],pool,'20260510000000'),[])

if __name__=='__main__':unittest.main()
