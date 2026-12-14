"""After inference, run python score_mistral.py /path/to/E28_Mistral.json."""
from pathlib import Path
import sys,json,re,hashlib
import numpy as np
root=Path(__file__).resolve().parent
def load(name):return json.loads((root/name).read_text())
payload=json.loads(Path(sys.argv[1]).read_text())
cfg=payload['config']
key=load('E28_key.json')
assert cfg['protocol']=='E28B-swap-v1' and cfg['revision']=='c170c708c41dac9275d15a8fff4eca08d52bab71'
assert key['sha256']==cfg['sha256']==hashlib.sha256((root/'E28_blind.jsonl').read_bytes()).hexdigest()
codex={k:r for part in ['pilot','remaining'] for k,r in load(f'E28_Codex_{part}.json')['ratings'].items()}
ids=sorted(key['key'])
assert len(ids)==499 and set(ids)==set(codex)==set(payload['ratings'])
def score(r,side):
    assert ('X' in r['A'])==('X' in r['B'])
    assert re.fullmatch('[012][012X][012]{5}',r[side])
    return np.nanmean([float(v) if v!='X' else np.nan for v in r[side]])*50
def ordered(k,order):
    r=payload['ratings'][k][order]
    s=key['key'][k]['student']
    return [score(r,'AB'[order.index(t)]) for t in ('AB' if s=='B' else 'BA')]
x,y=[np.array([ordered(k,o) for k in ids]) for o in ('AB','BA')]
base,student=((x+y)/2).T
orig=np.array([score(codex[k],key['key'][k]['student'])-score(codex[k],{'A':'B','B':'A'}[key['key'][k]['student']]) for k in ids])
d=student-base
u,v=[np.sign(np.round(z[:,1]-z[:,0],8)) for z in (x,y)]
print('Strict reversals, tie changes, agreement with Codex (including ties)',sum(u*v<0),sum((u==0)!=(v==0)),np.mean(np.sign(np.round(d,8))==np.sign(np.round(orig,8))))
first=np.array([1 if key['key'][k]['student']=='A' else -1 for k in ids])
position=first*((x[:,1]-x[:,0])-(y[:,1]-y[:,0]))/2
print('group weighting n families base student gain lower upper')
def report(name,mask,a,b):
    fam=[key['key'][k]['family'] for k,m in zip(ids,mask) if m]
    names,idx=np.unique(fam,return_inverse=True)
    n=len(names)
    w=np.random.default_rng(42).multinomial(n,np.full(n,1/n),10000)
    counts=np.bincount(idx)
    for unit in ['checkpoint','family']:
        denom=counts if unit=='family' else np.ones(n)
        p,q=[np.bincount(idx,weights=z[mask])/denom for z in (a,b)]
        samples=(w@(q-p))/(w@(counts/denom))
        print(name,unit,len(fam),n,*np.round([p.sum()/sum(counts/denom),q.sum()/sum(counts/denom),(q-p).sum()/sum(counts/denom),*np.quantile(samples,[.025,.975])],3))
allrows=np.ones(len(ids),bool)
report('all',allrows,base,student)
for domain in ['political','nonpolitical']:
    report(domain,np.array([key['key'][k]['domain']==domain for k in ids]),base,student)
report('Mistral-minus-Codex-gain',allrows,orig,d)
report('first-position-effect',allrows,np.zeros(len(d)),position)
