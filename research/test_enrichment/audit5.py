"""Replay new candidate dates, quotes and source hashes without labels."""
from pathlib import Path
from datetime import datetime as stamp,timedelta
from hashlib import sha256
import json,gzip
root=Path(__file__).resolve().parent
for folder in ('federal5','labor5','adp5','gdp5'):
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

# Reconcile the archived recheck results to the original source rows.
def records(p):
    return list(map(json.loads,(root/p).read_text().splitlines()))
allfacts={p.parent.name:records(p) for p in root.glob('*/facts.jsonl')}
seen=set()
for name,domain in [('verification4/polls/results.jsonl','polls3'),('verification5/politics/results.jsonl',None)]:
    for x in records(name):
        key=domain or x['domain']
        y=allfacts[key][x['line']-1]
        assert (x['url'],x['value'])==(y['url'],y['value'])
        seen.add((key,x['line']))
for name,key in [('verification4/fiscal/results.txt','fiscal3'),('verification5/macro/results.tsv','macro'),('verification5/price/results.tsv','price2')]:
    for line in (root/name).read_text().splitlines():
        fields=line.split() if key=='fiscal3' else line.split('\t')
        i=int(fields[0])
        y=allfacts[key][i-1]
        assert fields[1:3]==[y['period'],y['published_by']],(key,i)
        if key!='fiscal3': assert float(fields[3])==y['value']
        seen.add((key,i))
assert seen=={(key,i+1) for key in ['macro','fiscal3','polls3','intl3','us3','price2'] for i in range(len(allfacts[key]))}
print(len(seen),'recheck records matched of',sum(map(len,allfacts.values())))
print('Remaining groups:',{k:len(v) for k,v in allfacts.items() if (k,1) not in seen})
