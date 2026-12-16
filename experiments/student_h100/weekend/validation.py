"""E09X and compact E09Z, using archived validation forecasts only."""
import csv, hashlib, json, sys, zipfile
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
H=D.parent
sys.path.insert(0,str(H))
import a40_e09m as m
from cpu import calibration as cal

rows=m.prepare()
meta={r['id']:r for r in csv.DictReader((H/'e09v/cases.csv').open())}
archive=H/'e09m/e09m.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='fe99dbac5119de993cd2d3018e0141aafd3fc6dc8062fa3cce0045baa4fe0037'
with zipfile.ZipFile(archive) as z:
    for i,b in enumerate(m.batches(rows)):
        for r,x in zip(b,json.loads(z.read(m.path(i,'removed').name)),strict=True):
            assert r['id']==x['id'] and x['p']==m.v.parse(x['answer'],not x['cutoff'])
            r['removed']=x['p']
assert set(meta)=={r['id'] for r in rows} and len(rows)==324
labels=json.loads((H/'validation_labels_DO_NOT_PROMPT.json').read_text())
fit=json.loads(cal.FIT.read_text())
train=cal.training()
assert cal.fingerprint(train)==fit['train_sha256']
assert not {r['family'] for r in train}&{r['family'] for r in rows}
previous={r['checkpoint_id']:r['crowd_probability'] for r in cal.rows(cal.DATA/'inputs.jsonl.gz') if r['split']=='validation'}
for r in rows:
    c=r['crowd']
    assert 0<c<1 and r['full']==float(meta[r['id']]['full'])
    r['prior']=previous[r['previous']]
    r['calibrated']=float(cal.sigmoid(fit['beta'][0]+fit['beta'][1]*np.log(c/(1-c))))
    r['shrink']=.9*c+.05
    r['P']=c if r['repeated'] else r['full']
    r['R']=r['removed'] if r['repeated'] else r['full']
    r['gain']=(r['removed']-labels[r['event']])**2-(r['full']-labels[r['event']])**2

def ci(point,boot):
    return [float(point),*np.quantile(boot,[.025,.975]).tolist()]

def evaluate(g):
    fam,ix,n=np.unique([r['family'] for r in g],return_inverse=True,return_counts=True)
    draws=np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
    result=dict(n=len(g),families=len(n))
    for mode in ('family','checkpoint'):
        def average(values):
            s=np.bincount(ix,weights=values)
            w=n
            if mode=='family':
                s,w=s/n,np.ones_like(n)
            return s.sum()/w.sum(),draws@s/(draws@w)
        loss={a:average([(r[a]-labels[r['event']])**2 for r in g]) for a in ('crowd','prior','calibrated','shrink','P','full','R')}
        result[mode]=dict(brier={a:float(v[0]) for a,v in loss.items()},R_gain={a:ci(v[0]-loss['R'][0],v[1]-loss['R'][1]) for a,v in loss.items() if a!='R'})
    return result

def contrast(g,paired=False):
    groups=[[r for r in g if r['change']==k] for k in ['new_measure','repeated']]
    sets=[{r['family'] for r in z} for z in groups]
    f=sorted(set.intersection(*sets) if paired else set.union(*sets))
    draws=np.random.default_rng(42).multinomial(len(f),np.full(len(f),1/len(f)),10000)
    out={}
    for mode in ['family','checkpoint']:
        totals=[]
        for z in groups:
            x=[[r['gain'] for r in z if r['family']==k] for k in f]
            w=np.array(list(map(len,x)))
            s=np.array(list(map(sum,x)))
            if mode=='family':
                s,w=s/np.maximum(w,1),(w>0).astype(float)
            totals.append((s.sum()/w.sum(),draws@s,draws@w,int(sum(map(len,x)))))
        a,b=totals
        ok=(a[2]>0)&(b[2]>0)
        out[mode]=dict(new=a[0],repeat=b[0],difference=ci(a[0]-b[0],a[1][ok]/a[2][ok]-b[1][ok]/b[2][ok]),valid=int(ok.sum()),n=[a[3],b[3]],families=len(f))
    return out
report={'Z':evaluate(rows),'X':contrast(rows),'common':contrast(rows,True),'ex_brazil':contrast([r for r in rows if r['family']!='brazil-elections-2026'])}
ref=json.loads((H/'e09r/scores.json').read_text())['all']
for mode in ['family','checkpoint']:
    np.testing.assert_allclose(report['Z'][mode]['R_gain']['crowd'],ref[mode]['gain95']['E09R_vs_crowd'],atol=1e-12)
(D/'validation.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
for k,v in report.items():print(k,v['family'])
