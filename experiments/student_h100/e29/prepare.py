import json,random,re,collections,hashlib
from pathlib import Path
root=Path('../e28')
key=json.loads((root/'E28_key.json').read_text())
raw=(root/'E28_blind.jsonl').read_bytes()
assert hashlib.sha256(raw).hexdigest()==key['sha256']
rng=random.Random(29)
cases=list(map(json.loads,raw.splitlines()))
rng.shuffle(cases)
families=collections.Counter()
strata=collections.Counter()
pool=[]
for r in cases:
    k=key['key'][r['case']]
    q=float(re.search(r'The crowd probability for Yes is (\d\.\d+)',r['context'][1])[1])
    p=[re.search(r'PROBABILITY:\s*(\d*\.?\d+)\s*$',r[a]) for a in 'AB']
    if not all(p):continue
    holds=sum(float(x[1])==q for x in p)
    pool.append((r,k['family'],k['domain']+str(holds)))
chosen=[]
while len(chosen)<48:
    entry=min(pool,key=lambda e:(families[e[1]],strata[e[2]]))
    pool.remove(entry)
    r,f,s=entry
    families[f]+=1
    strata[s]+=1
    chosen.append(r)
rng.shuffle(chosen)
print(len(families),strata)
lookup={}
for i,r in enumerate(chosen):
    code=f'H{i+1:02}'
    swap=rng.choice([False,True])
    lookup[code]=[r['case'],swap]
    r['case']=code
    if swap:r['A'],r['B']=r['B'],r['A']
Path('lookup.json').write_text(json.dumps(lookup,indent=2))
Path('review.html').write_text(Path('form.template').read_text().replace('SAMPLE_DATA',json.dumps(chosen).replace('<',r'\u003c')))
