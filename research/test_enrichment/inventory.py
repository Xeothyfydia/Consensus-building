"""Export only timing, IDs and text signatures from the blind source branch."""
from pathlib import Path
import json,hashlib,subprocess
root=Path(__file__).resolve().parent
rev='d701229f44b37130faca9626af015f555af9a3be'
def read(name):
    return map(json.loads,subprocess.check_output(['git','show',rev+':experiments/test_checkpoint_evidence/'+name+'.jsonl'],cwd=root).splitlines())
sig={}
for name in [f'batch{i}' for i in range(1,10)]+['hard_number_upgrade']:
    for r in read(name+'_evidence'):
        sig[r['checkpoint_id']]=hashlib.sha256(json.dumps([x['text'] for x in r['evidence']]).encode()).hexdigest()
assert len(sig)==443
with (root/'inventory.jsonl').open('w') as out:
    for r in read('inventory'):
        assert r['split']=='test'
        s={k:r[k] for k in ('checkpoint_id','event_key','family','crowd_observed_at_utc','as_of_utc')}
        print(json.dumps(dict(s,baseline_text_hash=sig.pop(r['checkpoint_id']))),file=out)
assert not sig
