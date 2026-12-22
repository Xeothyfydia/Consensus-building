"""Verify selection, input precision, source bytes and new releases. No labels."""
import csv, gzip, hashlib, json
from datetime import datetime as dt, timedelta
from pathlib import Path

root=Path(__file__).resolve().parent
def read(p):
    return list(map(json.loads,p.read_text().splitlines()))
def digest(raw):
    return hashlib.sha256(raw).hexdigest()
def rank(e):
    rows=e['checkpoints']
    return abs(rows[len(rows)//2]['crowd_probability']-.5),e['event_key']
result=[]
for f in sorted(root.glob('*6/*_events.jsonl')):
    d=f.parent
    event,=read(f)
    candidates=[json.loads(p.read_text()) for p in d.glob(event['parent_event']+'-*.json')]
    assert sorted(x['event_key'] for x in candidates)==sorted(event['eligible_sibling_contracts'])
    best=min(candidates,key=rank)
    assert best['event_key']==event['event_key']
    hashes={digest(gzip.open(p).read()) for p in d.glob('*.gz')}
    facts=read(f.with_name(f.name.replace('events','timeline')))
    rows=read(f.with_name(f.name.replace('events','checkpoints')))
    assert all(x['raw_source_sha256'] in hashes for x in facts)
    previous=set()
    for r,p in zip(rows,best['checkpoints'],strict=True):
        assert all(r[k]==v for k,v in p.items())
        t,q=map(dt.fromisoformat,[r['as_of_utc'],r['crowd_observed_at_utc']])
        assert float(r['input'].split('Crowd YES probability: ')[1][:-1])==r['crowd_probability']
        eligible=[x for x in facts if dt.fromisoformat(x['available_by_utc'])<q and dt.fromisoformat(x['available_by_utc'])+timedelta(days=1)<=t]
        assert [x['entry_id'] for x in eligible]==r['visible_entry_ids']
        sources={x['source_url'] for x in eligible}
        assert sources>previous
        result.append(dict(candidate=d.name,id=r['checkpoint_id'],quote=q.isoformat(),p=r['crowd_probability'],
            cumulative_entries=len(eligible),cumulative_sources=len(sources),new_sources=len(sources-previous),
            latest_bound=max(dt.fromisoformat(x['available_by_utc']) for x in eligible).isoformat(),
            input_sha256=digest(r['input'].encode())))
        previous=sources
    print(d.name,len(rows),'checkpoints',len(facts),'facts',len(previous),'releases')
assert result
with (root/'pass6_candidates.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=result[0],lineterminator='\n')
    w.writeheader()
    w.writerows(result)
