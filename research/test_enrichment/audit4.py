"""Replay new candidate dates, quotes and source hashes without labels."""
from pathlib import Path
from datetime import datetime as stamp,timedelta
from hashlib import sha256
import json,gzip
root=Path(__file__).resolve().parent
for folder in ('energy4','labor4','layoffs4'):
    d=root/folder
    hashes={sha256(gzip.open(p).read()).hexdigest() for p in d.glob('*.gz')}
    def load(kind):
        p,=d.glob('*_'+kind+'.jsonl')
        return list(map(json.loads,p.read_text().splitlines()))
    entries=load('timeline')
    rows=load('checkpoints')
    assert all(x['raw_source_sha256'] in hashes for x in entries)
    past=set()
    for r in rows:
        q,t=map(stamp.fromisoformat,(r['crowd_observed_at_utc'],r['as_of_utc']))
        assert float(r['input'].split('Crowd YES probability: ')[1][:-1])==r['crowd_probability']
        eligible=[x for x in entries if stamp.fromisoformat(x['available_by_utc'])<q and stamp.fromisoformat(x['available_by_utc'])+timedelta(days=1)<=t]
        assert [x['entry_id'] for x in eligible]==r['visible_entry_ids']
        urls={x['source_url'] for x in eligible}
        assert urls>past
        past=urls
    print(folder,len(rows),'checkpoints',len(entries),'entries',len(past),'releases')
