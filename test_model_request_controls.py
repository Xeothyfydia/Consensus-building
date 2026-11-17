import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import pilot
from three_model_flat_test import validate_flat

class RequestControlTests(unittest.TestCase):
    def test_budget_and_reasoning_are_recorded_and_change_cache_identity(self):
        response={'id':'test','model':'test:free','usage':{'cost':0},'choices':[{'message':{'content':'{"probability":0.5}'}}]}
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ,{'OPENROUTER_API_KEY':'test-placeholder'}):
            with patch.object(pilot.urllib.request,'urlopen',return_value=io.BytesIO(json.dumps(response).encode())) as call:
                pilot.call(Path(tmp),'forecast','test:free',{'task':'test'},'forecast',max_tokens=8192,reasoning={'enabled':False})
                body=json.loads(call.call_args.args[0].data)
                self.assertEqual(body['max_tokens'],8192);self.assertEqual(body['reasoning'],{'enabled':False})
                self.assertEqual(body['provider']['max_price'],{'prompt':0,'completion':0})
            with self.assertRaisesRegex(RuntimeError,'Changed request'):
                pilot.call(Path(tmp),'forecast','test:free',{'task':'test'},'forecast',max_tokens=8192,reasoning={'enabled':True})
    def test_flat_update_respects_cap_and_gate(self):
        obj={'probability':.61,'reason':'Follow the dated market baseline.','evidence_ids':['C1'],'update_type':'consensus_only','counterargument':'Evidence is sparse.'}
        validate_flat(obj,{'C1'},.61,.57)
        with self.assertRaises(ValueError):validate_flat(dict(obj,probability=.63),{'C1'},.61,.57)
        with self.assertRaises(ValueError):validate_flat(dict(obj,probability=.70),{'C1'},.61,.40)

if __name__=='__main__':unittest.main()
