"""Blinded family replication. Run without flags to prepare and recover."""
import sys, re, json, subprocess, hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent))
from cpu.calibration import training, rows, DATA
from e19b.precision import exact, QUOTE
from e40 import SYSTEM, FIELD, END

def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()

def prompt(r):
    u=r['messages'][1]['content']
    pre,price,rest=re.split(r'\nAs of \d{4}-\d\d-\d\d, the crowd probability is (\d\.\d{3})\.\n',u)
    facts,p,_=re.split(r'The crowd probability for Yes is (\d\.\d{3})\.',rest)
    assert price==p
    facts=facts.strip()
    if facts:
        if facts.startswith('HARD NUMBERS\nThe hard numbers'):
            facts=facts.split('\n\n',1)[1]
        else:
            assert facts.startswith('Additional dated evidence:\n')
            facts=facts.split('\n',1)[1]
        facts='HARD NUMBERS\n'+facts
    quote=QUOTE.findall(exact(r)['messages'][1]['content'])[0][1]
    assert float(quote)==r['crowd_probability']
    return '\n\n'.join([SYSTEM,(pre.rstrip()+'\n\n'+facts).strip(),FIELD+quote,END])

train=training()
v=[r for r in rows(DATA/'inputs.jsonl.gz') if r['split']=='validation']
for k in ('family','event_key'):
    assert not {r[k] for r in train}&{r[k] for r in v}
key=lambda r:r['checkpoint_id']
by=defaultdict(dict)
for r in sorted(train,key=lambda r:sha('replication1/'+key(r))):
    by[r['family']].setdefault(r['event_key'],r)
groups=[[] for _ in range(45)]
for f in sorted(by,key=lambda f:(-len(by[f]),sha(f))):
    order=sorted(range(45),key=lambda i:(len(groups[i]),sha(f+str(i))))
    for i,r in zip(order,list(by[f].values())[:3]):
        groups[i].append(r)
assert len(by)==184 and all(len(g)==len(set(r['family'] for r in g))==5 for g in groups)
def freeze(path,content):
    if path.exists():assert path.read_text()==content,path
    else:
        with path.open('x') as out:out.write(content)
manifest=[]
pred={}
for i,g in enumerate(groups):
    name=f'{i:02d}'
    folder=Path('/tmp/replication1')/name
    folder.mkdir(exist_ok=True,parents=True)
    packet='\n\n'.join(f'CASE {j}\n'+prompt(r) for j,r in enumerate(g,1))
    freeze(folder/'in',packet)
    manifest.extend([dict(batch=name,id=key(r),prompt_hash=sha(prompt(r))) for r in g])
    src=folder/'out'
    dst=H/'responses'/f'{name}.txt'
    if not dst.exists() and not src.exists():continue
    raw=(dst if dst.exists() else src).read_text().strip()
    chunks=re.split(r'(?m)^CASE (\d+)\s*\n',raw)
    assert len(chunks)==11 and not chunks[0],name
    for j,r in enumerate(g,1):
        m=re.fullmatch(r'RATIONALE:\s*(.+?)\s*PROBABILITY:\s*(\d*\.?\d+)',chunks[2*j].strip(),re.S)
        assert chunks[2*j-1]==str(j) and m and m[1].strip() and 0<=float(m[2])<=1,name
        pred[key(r)]=float(m[2])
    dst.parent.mkdir(exist_ok=True)
    freeze(dst,raw+'\n')
freeze(H/'manifest.jsonl',''.join(json.dumps(x)+'\n' for x in manifest))
print(len(manifest),len(pred))
if '--score' in sys.argv:
    assert len(pred)==225
    def get(f):
        return json.loads(subprocess.check_output(['git','show','18a3491f9bc69af77463d72442996ab1a131487f:training_data/'+f]))
    labels={r['event_key']:r['label'] for r in get('simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json')}
    for group in ['expansion','validation_extension']:
        for k,a in get('multi_checkpoint_v1/'+group+'_labels_DO_NOT_PROMPT.json').items():
            labels[k]=float(a['outcome_prices'][a['outcomes'].index('Yes')])
    sample=sum(groups,[])
    def score(rs):
        fam=defaultdict(list)
        for r in rs:
            y=labels[r['event_key']]
            assert y in [0,1]
            fam[r['family']].append([(p-y)**2 for p in [r['crowd_probability'],pred[key(r)]]])
        n=np.array(list(map(len,fam.values())))
        a=np.array([np.sum(x,axis=0) for x in fam.values()])
        j=np.random.default_rng(42).integers(len(n),size=(10000,len(n)))
        print(len(rs),len(n),'crowd teacher gain CI minLOO')
        for mode,x,w in [('checkpoint',a,n),('family',a/n[:,None],np.ones_like(n))]:
            d=x[:,0]-x[:,1]
            print(mode,*list(x.sum(axis=0)/w.sum()),d.sum()/w.sum(),np.quantile(d[j].sum(1)/w[j].sum(1),[.025,.975]),min((d.sum()-d)/(w.sum()-w)))
    score(sample)
    for domain in ['political','nonpolitical']:
        print(domain)
        score([r for r in sample if r['domain']==domain])
