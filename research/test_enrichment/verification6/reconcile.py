"""Check evidence coverage, temporal eligibility and the effect of stricter lags. No labels."""
import csv,hashlib,json
from collections import Counter
from datetime import datetime as DT,timedelta as TD
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parent
def load(path):
    return list(map(json.loads,(root/path).read_text().splitlines()))
def key(r):
    return json.dumps(r,ensure_ascii=False,sort_keys=True)
facts={(p.parent.name,i):x for p in sorted(root.glob('*/facts.jsonl')) for i,x in enumerate(load(p),1)}
assert len(facts)==432 and len({key(x) for x in facts.values()})==432
reviews={}
for batch,group,folder in [(4,'polls','polls3'),(5,'politics',None),(6,'canada','elections'),(6,'germany','elections'),(6,'polls','polls2'),(6,'technology','tech3'),(6,'financial',None)]:
    path=f'verification{batch}/{group}/results.jsonl'
    for r in load(path):
        k=(folder or r['domain'],r['line'])
        assert k not in reviews,k
        f=facts[k]
        assert f['url']==r['url'] and f['value']==r['value'],k
        status=r['status'] if batch==6 else 'matched'
        assert status in {'matched','partial','mismatch','unavailable'}
        reviews[k]=(batch,path,status)
for batch,group,folder in [(4,'fiscal','fiscal3'),(5,'macro','macro'),(5,'price','price2')]:
    path=f'verification{batch}/{group}/results.'+('txt' if batch==4 else 'tsv')
    for line in (root/path).read_text().splitlines():
        fields=line.split() if batch==4 else line.split('\t')
        k=folder,int(fields[0])
        f=facts[k]
        assert k not in reviews and fields[1:3]==[f['period'],f['published_by']]
        if batch==5: assert float(fields[3])==f['value']
        reviews[k]=(batch,path,'matched')
assert reviews.keys()==facts.keys(),facts.keys()-reviews.keys()
inv=load('inventory.jsonl')
actual={r['checkpoint_id']:{key(x) for x in r['supplement']} for r in load('supplements.jsonl')}
assert len(inv)==len(actual)==443
ledger=[]
for (folder,i),x in facts.items():
    batch,path,status=reviews[folder,i]
    observed=DT.fromisoformat(x['published_by'])
    def eligible(r):
        t,q=map(DT.fromisoformat,[r['as_of_utc'],r['crowd_observed_at_utc']])
        return r['event_key']==x['event_key'] and observed<q and observed+TD(days=1)<=t
    ids=[r['checkpoint_id'] for r in inv if eligible(r)]
    assert ids and set(ids)=={k for k,g in actual.items() if key(x) in g}
    ledger.append(dict(folder=folder,line=i,pass_number=batch,review=path,status=status,
        event=x['event_key'],series=x['series'],period=x['period'],value=x['value'],unit=x['unit'],
        published_by=x['published_by'],url=x['url'],checkpoint_count=len(ids),first=min(ids),last=max(ids),
        fact_sha256=hashlib.sha256(key(x).encode()).hexdigest()))
for scope in [6,None]:
    g=[r for r in ledger if scope is None or r['pass_number']==scope]
    print(scope,len(g),Counter(x['status'] for x in g),len({(x['url'],x['series'],x['period'],x['value']) for x in g}),'distinct')
    for x in g:
        if scope and x['status']!='matched':print(x['folder'],x['line'],x['first'],x['checkpoint_count'])
with (here/'ledger.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=ledger[0],lineterminator='\n')
    w.writeheader()
    w.writerows(ledger)

# Metadata sensitivity, separate from the original eligibility and value check.
# An edit can be unrelated to the figure. This is an intentionally strict scenario.
edits={}
for path,folder in [('verification4/polls','polls3'),('verification5/politics',None),('verification6/canada','elections')]:
    for r in load(path+'/results.jsonl'):
        if r.get('modified'):
            edits[folder or r['domain'],r['line']]=DT.fromisoformat(r['modified'])
import re
for r in load('verification6/polls/results.jsonl'):
    m=re.search(r'(?:Updated |PDF modified )(\d{4}-\d\d-\d\dT[\d:]+[+-][\d:]+)',r['details'])
    if m: edits['polls2',r['line']]=DT.fromisoformat(m[1])
audit=[]
for k,edit in sorted(edits.items()):
    x=facts[k]
    if edit<=DT.fromisoformat(x['published_by']):continue
    eligible=[r for r in inv if key(x) in actual[r['checkpoint_id']]]
    lost=[r['checkpoint_id'] for r in eligible if edit>=DT.fromisoformat(r['crowd_observed_at_utc']) or edit+TD(days=1)>DT.fromisoformat(r['as_of_utc'])]
    audit.append(dict(folder=k[0],line=k[1],url=x['url'],original_bound=x['published_by'],modified=edit.isoformat(),links=len(eligible),flagged=lost))
(here/'edit_sensitivity.json').write_text(json.dumps(audit,indent=2)+'\n')
print(len(edits),'edits considered',len(audit),'post-bound',len({i for r in audit for i in r['flagged']}),'affected checkpoints')
for r in audit:
    if r['flagged']:print(r['folder'],r['line'],len(r['flagged']),r['flagged'][0])
locked={r['id']:r for r in load('blind.lock.jsonl')}
flagged={k for r in audit for k in r['flagged']}
print('Strict timing scenarios by actual cohort and route',Counter((locked[k]['cohort'],locked[k]['route']) if k in locked else ('first','excluded') for k in flagged))
print('Total potentially affected links',sum(len(r['flagged']) for r in audit))
