"""Outcome-free supplementary family weights. Never reassign a split."""
import csv, json, math, hashlib
from collections import Counter
from pathlib import Path
from transition7 import ROOT, read

data=ROOT.parents[1]/'training_data/multi_checkpoint_v1'
cat=json.loads((data/'family_categories.json').read_text())['families']
excluded=set((ROOT/'excluded_train8.txt').read_text().splitlines())
source=read(data/'full/checkpoints.jsonl')
train=[r for r in source if r['split']=='train' and r['checkpoint_id'] not in excluded]
val=[r for r in source if r['split']=='validation']
assert len(train)==2061 and len(val)==499
ids={r['checkpoint_id']:r['family'] for r in read(ROOT/'inventory.jsonl')}
primary={ids[r['id']] for r in read(ROOT/'blind.lock.jsonl') if r['cohort']=='primary'}
sets=dict(train={r['family'] for r in train},validation={r['family'] for r in val},
          test=set(ids.values()),primary=primary)
assert [len(v) for v in sets.values()]==[184,33,66,34]
assert not (sets['train'] & sets['validation'] or sets['test'] & (sets['train']|sets['validation']))
counts={s:Counter(cat[f] for f in families) for s,families in sets.items()}
keys=sorted(counts['train'])
assert all(sorted(c)==keys for c in counts.values())
def shares(s):
    return {k:counts[s][k]/len(sets[s]) for k in keys}
targets={s:shares(s) for s in ('train','validation')}
targets['midpoint']={k:(targets['train'][k]+targets['validation'][k])/2 for k in keys}

def write(file,rows):
    with (ROOT/file).open('w',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def quotas(n):
    raw={k:n*targets['midpoint'][k] for k in keys}
    seats={k:int(raw[k]) for k in keys}
    for k in sorted(keys,key=lambda k:(seats[k]-raw[k],k))[:n-sum(seats.values())]:
        seats[k]+=1
    return seats

# Largest panel for which all eight categories are present in their rounded allocation.
# Stable hash breaks within-category ties without using evidence, labels or quotes.
for n in range(len(primary),0,-1):
    panel=quotas(n)
    if all(0<panel[k]<=counts['primary'][k] for k in keys):
        break
else:
    raise ValueError('No feasible panel')
pick=set()
for k in keys:
    options=sorted((f for f in primary if cat[f]==k),key=lambda f:hashlib.sha256(('balance8/'+f).encode()).digest())
    pick.update(options[:panel[k]])
assert len(pick)==n
rows=[]
for f in sorted(primary):
    k=cat[f]
    rows.append(dict(family=f,category=k,panel=int(f in pick),
                     **{s:t[k]/counts['primary'][k] for s,t in targets.items()}))
for name,t in targets.items():
    for k in keys:
        assert math.isclose(sum(r[name] for r in rows if r['category']==k),t[k])
    print(name,'effective families',round(1/sum(r[name]**2 for r in rows),2))
write('family_weights8.csv',rows)
mix=[dict(category=k,**{s:round(100*shares(s)[k],3) for s in sets},
          midpoint=round(100*targets['midpoint'][k],3),panel_count=panel[k],
          panel_pct=round(100*panel[k]/n,3),target_50=quotas(50)[k]) for k in keys]
write('mix8.csv',mix)
print('Panel size',n)
