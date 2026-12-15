"""Freeze valid batches and export only after exact training coverage."""
import sys,re,json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'fresh_replication'))
from replicate import H,train,manifest,sha,key,prompt,SYSTEM,freeze
used={m['id'] for m in manifest}
assert len(used)==225
pending=[r for r in train if key(r) not in used]
n=max(Counter(r['family'] for r in pending).values())
groups=[[] for _ in range(n)]
by={}
for r in pending:by.setdefault(r['family'],[]).append(r)
for f,rs in sorted(by.items(),key=lambda a:(-len(a[1]),a[0])):
    order=sorted(range(n),key=lambda i:(len(groups[i]),sha(f+str(i))))
    for i,r in zip(order,sorted(rs,key=lambda x:sha(key(x)))):groups[i].append(r)
outputs={}
def collect(name,ids,raw):
    chunks=re.split(r'(?m)^CASE (\d+)\s*\n',raw.strip())
    assert not chunks[0] and len(chunks)==1+2*len(ids),name
    for j,k in enumerate(ids,1):
        answer=chunks[2*j].strip()
        m=re.fullmatch(r'RATIONALE:\s*(.+?)\s*PROBABILITY:\s*(\d*\.?\d+)',answer,re.S)
        assert chunks[2*j-1]==str(j) and k not in outputs and m and 0<=float(m[2])<=1,name
        assert 1<=len(m[1].split())<=80 and 'PROBABILITY:' not in m[1],name
        outputs[k]=(name,answer,float(m[2]))
for name in sorted(set(m['batch'] for m in manifest)):
    collect('rep'+name,[m['id'] for m in manifest if m['batch']==name],(H/'responses'/f'{name}.txt').read_text())
missing=[]
records=[]
for i,g in enumerate(groups):
    assert len(set(r['family'] for r in g))==len(g)
    name=f't{i:04d}'
    folder=Path('/tmp/teacher-fresh-v2')/name
    folder.mkdir(parents=True,exist_ok=True)
    packet='\n\n'.join(f'CASE {j}\n'+prompt(r) for j,r in enumerate(g,1))
    records.append(dict(batch=name,ids=[key(r) for r in g],sha256=sha(packet)))
    dest=ROOT/'responses'/f'{name}.txt'
    src=folder/'out'
    if not dest.exists():
        freeze(folder/'in',packet)
        if not src.exists():
            missing.append(name)
            continue
    raw=(dest if dest.exists() else src).read_text()
    collect(name,records[-1]['ids'],raw)
    dest.parent.mkdir(exist_ok=True)
    freeze(dest,raw.strip()+'\n')
freeze(ROOT/'manifest.jsonl',''.join(json.dumps(x)+'\n' for x in records))
print('Valid targets',len(outputs),'of 2061. Pending batches',len(missing),'of',n,missing[:12])
if not missing:
    assert set(outputs)==set(map(key,train)) and len(outputs)==2061
    export=[]
    for r in train:
        name,answer,p=outputs[key(r)]
        sysmsg,user=prompt(r).split('\n\n',1)
        assert sysmsg==SYSTEM
        export.append(dict(checkpoint_id=key(r),split='train',family=r['family'],batch=name,probability=p,
            messages=[dict(role=role,content=content) for role,content in zip(['system','user','assistant'],[sysmsg,user,answer])]))
    freeze(ROOT/'train.jsonl',''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in export))
