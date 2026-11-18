import unittest
from run_consensus_critique import validate, INSTRUCTION, schema

class CritiqueTests(unittest.TestCase):
    def test_direction_and_citations(self):
        def answer(p,d,ids):
            return {'probability':p,'decision':d,'reason':'Specific supplied evidence supports the stated direction.','evidence_ids':ids}
        self.assertFalse(validate(answer(.37,'increase',['fact']),.3,{'fact'}))
        self.assertTrue(validate(answer(.37,'decrease',['fact']),.3,{'fact'}))
        self.assertTrue(validate(answer(.3,'hold',['invented']),.3,{'fact'}))
        self.assertTrue(validate(answer(.31,'increase',[]),.3,{'fact'}))
        self.assertFalse(validate(answer(.3,'hold',[]),.3,{'fact'}))
    def test_free_magnitude_and_prompt(self):
        self.assertNotIn('enum',schema({'fact'})['properties']['probability'])
        self.assertIn('unproved assumptions',INSTRUCTION)
        self.assertIn('not necessarily its reasons',INSTRUCTION)
        self.assertIn('A possible weakness alone is not evidence',INSTRUCTION)
