import unittest
import io
import json
import os
import tempfile
from pathlib import Path
from unittest.mock import patch
import paid_checkpoint_test as paid
from paid_checkpoint_test import reserve,upper_bound,CAP_USD

class PaidBudgetTests(unittest.TestCase):
    def test_unexpected_served_model_stops_without_retry(self):
        response={'id':'test','model':'wrong-model','usage':{'cost':0},'choices':[{'message':{'content':'{\"probability\":0.5}'}}]}
        config={'id':'expected-model','provider':'test','input_cap':.4,'output_cap':1.6,'slug':'test'}
        with tempfile.TemporaryDirectory() as tmp, patch.object(paid,'OUT',Path(tmp)), patch.dict(os.environ,{'OPENROUTER_API_KEY':'test-placeholder'}):
            with patch.object(paid.urllib.request,'urlopen',return_value=io.BytesIO(json.dumps(response).encode())) as network:
                with self.assertRaisesRegex(RuntimeError,'Unexpected served model'):
                    paid.call(Path(tmp)/'case','before',config,{'task':'test'})
                self.assertEqual(network.call_count,1)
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
