"""Offline replay of the seventh candidate pass, without scoring."""
import gzip
import hashlib
import subprocess
import sys
from transition7 import ROOT, read, stamp, transitions
import json

if not __debug__:
    raise RuntimeError('Enable assertions')

for name in ('energy7','labor7'):
    d=ROOT/name
    def snapshot():
        return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in d.glob('*.jsonl')}
    before=snapshot()
    subprocess.run([sys.executable,'-B','build.py'],cwd=d,check=True)
    assert before==snapshot()
    for path in sorted(d.glob('*events.jsonl')):
        event,=read(path)
        key=event['event_key']
        ticker=key.split(':')[1]
        source=json.loads((d/(ticker+'.json')).read_text())
        assert event['rules_primary']==source['rules_primary']
        candles=json.load(gzip.open(d/'candles'/(ticker+'.json.gz')))
        rows=read(path.with_name(path.name.replace('events','checkpoints')))
        for r in rows:
            a=stamp(r['as_of_utc']).timestamp()
            point=max((p for p in candles['points'] if a-604800<=p['t']<a and p['spread']<=.10),key=lambda p:p['t'])
            assert point['t']==stamp(r['crowd_observed_at_utc']).timestamp()
            assert r['input'].endswith(f"Crowd YES probability: {point['p']}.")
            assert r['input'].startswith('Question: '+event['question']+'\n\nResolution criteria: '+event['rules_primary']+'\n')
        changes=list(transitions(path))
        assert all(t['retained_after_delay'] and t['after_prior_with_digit'] for t in changes)
        print(key,len(rows),len(changes))
subprocess.run([sys.executable,'-B','audit_extensions.py'],cwd=ROOT,check=True)
result=subprocess.check_output([sys.executable,'-B','review7/audit.py'],cwd=ROOT)
assert result==(ROOT/'review7/findings.jsonl').read_bytes()
