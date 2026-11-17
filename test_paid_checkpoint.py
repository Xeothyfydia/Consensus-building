import unittest
from paid_checkpoint_test import reserve,upper_bound,CAP_USD

class PaidBudgetTests(unittest.TestCase):
    def test_cap_prevents_next_attempt(self):
        ledger=[{'charged_or_reserved_usd':.49}]
        with self.assertRaises(RuntimeError):reserve(ledger,.02)
        self.assertEqual(len(ledger),1)
    def test_unknown_attempt_remains_reserved(self):
        ledger=[];row=reserve(ledger,.01)
        self.assertFalse(row['settled']);self.assertEqual(row['charged_or_reserved_usd'],.01)
    def test_upper_bound_includes_output_and_framing(self):
        bound=upper_bound([{'content':'abc'}],{'input_cap':.4,'output_cap':1.6},2048)
        self.assertGreater(bound,2048*1.6/1e6)
    def test_bad_reservation_rejected(self):
        for value in [float('nan'),-.1]:
            with self.assertRaises(RuntimeError):reserve([],value)

if __name__=='__main__':unittest.main()
