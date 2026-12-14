"""Run here with numpy and git commit c426dc2 available. No inference."""
from pathlib import Path
import subprocess,json,hashlib,re,gzip,csv
import numpy as np

def load(p): return json.loads(Path(p).read_text())
def git(p):
    return subprocess.check_output(['git','show','c426dc2f1b2ef300f8caaddcdfc2255dce638725:experiments/'+p])
data=Path('E28_blind.jsonl').read_bytes()
digest=hashlib.sha256(data).hexdigest()
ratings={}
for part in ('pilot','remaining'):
    r=load(f'E28_Codex_{part}.json')
    assert r['sha256']==digest and not ratings.keys() & r['ratings'].keys()
    ratings.update(r['ratings'])
assert set(ratings)=={f'R{i:03}' for i in range(1,500)}
for x in ratings.values():
    assert all(re.fullmatch('[012][012X][012]{5}',x[k]) for k in 'AB')
    assert ('X' in x['A'])==('X' in x['B']) and x['note'].strip()
key=load('E28_key.json')
assert key['sha256']==digest and key['key'].keys()==ratings.keys()
rows=[r for r in map(json.loads,gzip.decompress(git('teacher_cpu_preflight/inputs.jsonl.gz')).splitlines()) if r['split']=='validation']
inputs={r['checkpoint_id']:r for r in rows}
assert len(inputs)==len(rows)==499
labels=load('../validation_labels_DO_NOT_PROMPT.json')
arms={}
for model in ('base','student'):
    rec=[x for i in range(0,499,16) for x in json.loads(git(f'student_h100/reproducibility-v1/validation/{model}-{i}.json'))]
    assert [x['id'] for x in rec]==list(inputs)
    arms[model]={x['id']:x for x in rec}
cases=[]
for c in map(json.loads,data.splitlines()):
    k=c['case']
    m=key['key'][k]
    i=m['id']
    r=inputs[i]
    assert c['context']==[msg['content'] for msg in r['messages']]
    assert (m['family'],m['domain'])==(r['family'],r['domain'])
    z=dict(case=k,position=m['student'],**m)
    for model in arms:
        side=m['student'] if model=='student' else {'A':'B','B':'A'}[m['student']]
        a=arms[model][i]
        assert c[side]==a['answer']
        x=ratings[k][side]
        z[model]=[float(d) if d!='X' else np.nan for d in x]
        z[model+'_p']=a['probability']
        p=r['crowd_probability'] if a['probability'] is None else a['probability']
        z[model+'_loss']=(p-labels[r['event_key']])**2
    cases.append(z)
assert len(cases)==len(set(x['id'] for x in cases))==499
def col(k):return np.array([x[k] for x in cases])
fam=col('family')
a,b=col('base'),col('student')
qa,qb=[np.nanmean(x,axis=1)*50 for x in (a,b)]
gain=col('base_loss')-col('student_loss')
assert abs(gain.mean()-.043810)<1e-6
def draws(f):
    names,ix=np.unique(f,return_inverse=True)
    n=len(names)
    return np.random.default_rng(42).multinomial(n,np.ones(n)/n,10000),ix
def report(name,x,y,mask):
    x,y=x[mask],y[mask]
    d=y-x
    w,idx=draws(fam[mask])
    counts=np.bincount(idx)
    totals=np.bincount(idx,weights=d)
    for unit in ('checkpoint','family'):
        if unit=='family':
            x,y=[np.bincount(idx,weights=t)/counts for t in (x,y)]
            totals=totals/counts
            counts=np.ones_like(counts)
        lo,hi=np.quantile((w@totals)/(w@counts),[.025,.975])
        print(name,unit,len(d),len(counts),*(f'{v:.3f}' for v in (x.mean(),y.mean(),y.mean()-x.mean(),lo,hi)),*(int(h.sum()) for h in (y>x,y==x,y<x)))
allrows=np.ones(499,bool)
print('group weighting N families base student delta lo hi wins ties losses')
for name,mask in [('all',allrows),('political',col('domain')=='political'),('nonpolitical',col('domain')=='nonpolitical'),('noPilot',np.arange(499)>=12),('noBrazil',fam!='brazil-elections-2026'),('outsideTopTwo',~np.isin(fam,['brazil-elections-2026','us-iran-israel-2026'])),('parsed',col('base_p')!=None),('same_probability',col('base_p')==col('student_p')),('studentFirst',col('position')=='A'),('studentSecond',col('position')=='B')]:
    report(name,qa,qb,mask)
for j,n in enumerate('grounding numbers contract logic adjustment consistency uncertainty'.split()):
    report(n,a[:,j],b[:,j],~np.isnan(a[:,j]))
report('excludeConsistency',np.nanmean(np.delete(a,5,1),1)*50,np.nanmean(np.delete(b,5,1),1)*50,allrows)
for name,keep in [('all',allrows),('parsed',col('base_p')!=None)]:
    x,y=(qb-qa)[keep],gain[keep]
    w,idx=draws(fam[keep])
    def avg(z):return (w@np.bincount(idx,weights=z))/(w@np.bincount(idx))
    u,v=avg(x),avg(y)
    cor=(avg(x*y)-u*v)/np.sqrt((avg(x*x)-u*u)*(avg(y*y)-v*v))
    print(name,'Pearson',np.corrcoef(x,y)[0,1],np.quantile(cor,[.025,.975]))
for k in range(12): print(cases[k]['case'],key['key'][cases[k]['case']]['student'],round(qa[k],1),round(qb[k],1))
for model in arms:
    p=col(model+'_p')
    hold=np.array([v is not None and abs(v-inputs[z['id']]['crowd_probability'])<1e-8 for v,z in zip(p,cases)])
    for name,mask in [('held',hold),('moved',(~hold)&(p!=None))]:
        print(model,name,mask.sum(),'consistency',round(col(model)[mask,5].mean(),3))
