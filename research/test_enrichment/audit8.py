"""Rebuild candidates and check for new series observations without scoring."""
import json, subprocess, sys, re, csv
from datetime import timedelta
from transition7 import ROOT, read, stamp

if not __debug__:
    raise RuntimeError('Run with assertions enabled')
subprocess.run([sys.executable,'-B','audit_extensions.py'],cwd=ROOT,check=True)
old=ROOT.parents[1]/'training_data'
previous=[*read(ROOT/'inventory.jsonl')]
for path in [*(old/'simple_forecasting_v1/verification'/f'{s}.jsonl' for s in ('train','validation','test')),
             *(old/'multi_checkpoint_v1'/s/'checkpoints.jsonl' for s in ('full','pilot'))]:
    for x in read(path):
        previous.append({k:x[k] for k in ('event_key','family')})
out=[]
for name in ('science8','tech8','streaming8','resort8','corporate8'):
    d=ROOT/name
    before={p:p.read_bytes() for p in d.glob('*.jsonl')}
    subprocess.run([sys.executable,'-B','build.py'],cwd=d,check=True)
    assert all(p.read_bytes()==b for p,b in before.items())
    event,=read(next(d.glob('*events.jsonl')))
    assert not any(event['parent_event'] in p['event_key'] or event['family']==p['family'] for p in previous)
    entries=read(next(d.glob('*timeline.jsonl')))
    rows=read(next(d.glob('*checkpoints.jsonl')))
    assert len(rows)==5
    def value(x):
        if name=='science8':
            m=re.search(r'named systems observed so far: (\d+)',x['text'])
            return int(m[1]) if m else None
        if name=='streaming8':
            return int(re.search(r'No. (\d+)',x['text'])[1])
        return x['value']
    for a,b in zip(rows,rows[1:]):
        prior=stamp(a['as_of_utc'])
        q=stamp(b['crowd_observed_at_utc'])
        cutoff=stamp(b['as_of_utc'])
        assert cutoff<stamp(event['decisive_bound_utc'])
        assert b['input'].endswith(f"Crowd YES probability: {b['crowd_probability']}.")
        visible=[x for x in entries if x['entry_id'] in b['visible_entry_ids'] and value(x)!=None]
        last=[x for x in visible if x['entry_id'] in a['visible_entry_ids']][-1]
        fresh=[x for x in visible if x['entry_id'] not in a['visible_entry_ids']
               and x.get('observation_date',x['publication_date'])>prior.date().isoformat()
               and prior<stamp(x['available_by_utc'])<q and stamp(x['available_by_utc'])+timedelta(days=1)<=cutoff]
        assert fresh and any(value(t)!=value(last) for t in fresh)
        delayed=[x for x in fresh if stamp(x['available_by_utc'])+timedelta(days=1)<q
                 and stamp(x['available_by_utc'])+timedelta(days=2)<=cutoff]
        out.append(dict(checkpoint=b['checkpoint_id'],previous=a['checkpoint_id'],prior_value=value(last),
                        new_readings=len(fresh),latest_value=value(fresh[-1]),retained_after_delay=len(delayed),
                        entries=' '.join(x['entry_id'] for x in fresh)))
assert len(out)==20
with (ROOT/'measurements8.csv').open('w',newline='') as stream:
    writer=csv.DictWriter(stream,fieldnames=list(out[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)
print('New observations',sum(x['new_readings'] for x in out),'robust transitions',sum(x['retained_after_delay']>0 for x in out))
