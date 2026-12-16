"""Build a checkpoint-level supplement. Never read outcomes or model predictions."""
from pathlib import Path
from datetime import datetime,timedelta
from collections import Counter,defaultdict
import json,math
root=Path(__file__).resolve().parent
def read(path):
    return list(map(json.loads,(root/path).read_text().splitlines()))
def stamp(s):
    d=datetime.fromisoformat(s)
    assert d.utcoffset() is not None
    return d
def cutoff(r):
    return min(stamp(r[f]) for f in ('as_of_utc','crowd_observed_at_utc'))
def visible(x,r):
    published=stamp(x["published_by"])
    return published<cutoff(r) and published+timedelta(days=1)<=stamp(r["as_of_utc"])

def measure(x):
    s=x['series']
    return ('US real GDP growth' if s.startswith('US real GDP growth,') else s,x['unit'])
def latest(facts):
    groups=defaultdict(list)
    for x in facts:
        if x['unit']=='version' or x['series'].startswith('Starship test flight number'):continue
        groups[measure(x)].append(x)
    return {k:sorted(x['value'] for x in g if stamp(x['published_by'])==max(stamp(t['published_by']) for t in g)) for k,g in groups.items()}
inv=read('inventory.jsonl')
assert len(inv)==len({r['checkpoint_id'] for r in inv})==443
facts=defaultdict(list)
unique=set()
for section in sorted(p.parent.name for p in root.glob('*/facts.jsonl')):
    for x in read(section+'/facts.jsonl'):
        assert x['url'].startswith('https://') and x['proof'] and x['period'] and math.isfinite(x['value'])
        key=(x['event_key'],x['url'],x['series'],x['period'])
        assert key not in unique,key
        unique.add(key)
        facts[x['event_key']].append(x)
assert set(facts)<={r['event_key'] for r in inv}
prev={}
out=[]
used=set()
for r in sorted(inv,key=lambda x:(x['event_key'],x['as_of_utc'])):
    k=r['event_key']
    prior=prev.get(k)
    block=sorted([x for x in facts[k] if visible(x,r)],key=lambda x:(stamp(x['published_by']),x['url']))
    assert all(stamp(x["published_by"])+timedelta(days=1)<=stamp(r["as_of_utc"]) for x in block)
    used.update(map(id,block))
    if prior:
        last,old=prior
        assert cutoff(last)<cutoff(r)
        new=[x for x in block if not visible(x,last)]
        a,b=latest(old),latest(block)
        moved=sorted(s for s,u in a.keys()&b.keys() if a[s,u]!=b[s,u])
    else:
        new=[]; moved=[]
    out.append(dict(checkpoint_id=r['checkpoint_id'],family=r['family'],cutoff=cutoff(r).isoformat(),
                    previous=prior[0]['checkpoint_id'] if prior else None,
                    baseline_text_changed=bool(prior and last['baseline_text_hash']!=r['baseline_text_hash']),
                    new_releases=len(new),changed_series=moved,supplement=block))
    prev[k]=(r,block)
assert len(used)==len(unique)
assert len(prev)==93 and sum(r['baseline_text_changed'] for r in out)==9
(root/'supplements.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in out))
for field in ('supplement','new_releases','changed_series','baseline_text_changed'):
    g=[r for r in out if r[field]]
    print(field,len(g),len({r['checkpoint_id'].rsplit('@',1)[0] for r in g}),len({r['family'] for r in g}),Counter(r['family'] for r in g))
print('Combined text or new release',sum(bool(r['baseline_text_changed'] or r['new_releases']) for r in out))
print(len(unique),'links',len({(x['url'],x['period'],x['series'],x['value']) for g in facts.values() for x in g}),'distinct observations')
import csv
with (root/'coverage.csv').open('w') as stream:
    w=csv.writer(stream,lineterminator='\n')
    w.writerow(['family','event_key','checkpoints','supplemented','new_release_intervals','changed_value_intervals','baseline_text_changes'])
    for key in sorted(prev):
        group=[r for r in out if r['checkpoint_id'].rsplit('@',1)[0]==key]
        w.writerow([group[0]['family'],key,len(group),*[sum(bool(r[field]) for r in group)
                   for field in ('supplement','new_releases','changed_series','baseline_text_changed')]])
