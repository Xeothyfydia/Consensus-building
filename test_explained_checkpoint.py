import copy
import unittest
from explained_checkpoint_rerun import validate_explanation

class UpdateExplanationTests(unittest.TestCase):
    def proposal(self):
        return {'adjustment':0,'update_explanation':{'original_estimate':.4,'consensus_estimate':.667,'proposed_final_estimate':.667,'update_type':'consensus_only','drivers':[{'source_id':'C1','specific_fact':'Crowd baseline newly revealed.','already_supplied_before_consensus':False,'change_in_assessment':'Adopt the crowd baseline.'}],'what_changed':'The crowd forecast changes the estimate.'}}
    def test_exact_estimate_ownership(self):
        p=self.proposal();p['update_explanation']['original_estimate']=.667
        with self.assertRaises(ValueError):validate_explanation(p,.4,.667,{'C1','H1'})
    def test_own_estimate_is_not_evidence(self):
        p=self.proposal();p['update_explanation']['drivers'][0]['source_id']='M1'
        with self.assertRaises(ValueError):validate_explanation(p,.4,.667,{'C1','H1'})
    def test_exposure_of_crowd_and_archive_is_checked(self):
        p=self.proposal();p['update_explanation']['drivers'][0]['already_supplied_before_consensus']=True
        with self.assertRaises(ValueError):validate_explanation(p,.4,.667,{'C1'})
        p=self.proposal();p['update_explanation']['drivers'][0]['source_id']='A1'
        with self.assertRaises(ValueError):validate_explanation(p,.4,.667,{'A1'})
    def test_no_update_cannot_hide_large_shift(self):
        p=self.proposal();p['update_explanation']['update_type']='no_update'
        with self.assertRaises(ValueError):validate_explanation(p,.4,.667,{'C1'})
    def test_adoption_is_consensus_only(self):
        self.assertEqual(validate_explanation(self.proposal(),.4,.667,{'C1'})['update_type'],'consensus_only')

if __name__=='__main__':unittest.main()
