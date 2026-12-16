"""Replay E09R on the frozen validation predictions without model inference."""
import hashlib, json, sys, zipfile
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import a40_e09m as m

archive = HERE.parent/'e09m/e09m.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest() == 'fe99dbac5119de993cd2d3018e0141aafd3fc6dc8062fa3cce0045baa4fe0037'
rows = m.prepare()
assert len(rows) == len({r['id'] for r in rows}) == 324
with zipfile.ZipFile(archive) as z, zipfile.ZipFile(m.ARCHIVE) as original:
    meta = json.loads(z.read('manifest.json'))
    baseline = json.loads(original.read('manifest.json'))
    assert all(meta[k]==baseline[k] for k in ('torch','transformers','peft','revision','model','adapter'))
    assert meta['code']==hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest()
    assert meta['archive']==m.SHA and meta['prompts']==m.digest(rows)
    expected = json.loads(z.read('scores.json'))
    for n,batch in enumerate(m.batches(rows)):
        saved=json.loads(z.read(m.path(n,'removed').name))
        for r,x in zip(batch,saved,strict=True):
            assert r['id']==x['id'] and x['p']==m.v.parse(x['answer'],not x['cutoff'])
            assert 0<=x['p']<=1 and 0<=r['full']<=1
            r['removed']=x['p']
            r['E09P']=r['crowd'] if r['repeated'] else r['full']
            r['E09R']=r['removed'] if r['repeated'] else r['full']
labels=json.loads((HERE.parent/'validation_labels_DO_NOT_PROMPT.json').read_text())
names=['crowd','removed','full','E09P','E09R']
def evaluate(g):
    fam,ix,count=np.unique([r['family'] for r in g],return_inverse=True,return_counts=True)
    loss=np.array([[(r[k]-labels[r['event']])**2 for k in names] for r in g])
    sums=np.zeros((len(fam),len(names)))
    np.add.at(sums,ix,loss)
    draws=np.random.default_rng(42).multinomial(len(fam),np.full(len(fam),1/len(fam)),10000)
    out=dict(n=len(g),families=len(fam),changed=sum(not r['repeated'] for r in g))
    for mode,s,w in [('family',sums/count[:,None],np.ones(len(fam))),('checkpoint',sums,count)]:
        b=s.sum(0)/w.sum()
        boot=(draws@s)/(draws@w)[:,None]
        loo=(s.sum(0)-s)/(w.sum()-w)[:,None]
        assert np.allclose(b,loss.mean(0) if mode=='checkpoint' else
                           np.mean([loss[ix==i].mean(0) for i in range(len(fam))],axis=0))
        gain,omit={},{}
        for i,k in enumerate(names):
            for j,other in enumerate(names[:i]):
                key=k+'_vs_'+other
                gain[key]=[float(b[j]-b[i]),*np.quantile(boot[:,j]-boot[:,i],[.025,.975]).tolist()]
                delta=loo[:,j]-loo[:,i]
                omit[key]=[float(delta.min()),float(delta.max())]
        out[mode]=dict(brier=dict(zip(names,b.tolist())),gain95=gain,leave_one_family_out_range=omit)
    return out

changed=[r for r in rows if not r['repeated']]
repeated=[r for r in rows if r['repeated']]
assert len(changed)==103 and len(repeated)==221
def outside(g):
    return [r for r in g if r['family']!='brazil-elections-2026']
groups=dict(all=rows,without_brazil=outside(rows),changed=changed,repeated=repeated,
            new_measure=[r for r in changed if r['change']=='new_measure'],
            changed_without_brazil=outside(changed),paired_changed=changed)
results={key:evaluate(g) for key,g in groups.items()}
for key,s in results.items():
    for mode in ('family','checkpoint'):
        if key in expected:
            for metric in ('brier','gain95'):
                for name,val in expected[key][mode][metric].items():
                    np.testing.assert_allclose(s[mode][metric][name],val,atol=1e-12,rtol=0)
        if key in ('all','without_brazil'):
            print(key,mode,s[mode]['brier'])
            for name,vals in s[mode]['gain95'].items():
                if name.startswith('E09R'): print(name,np.round(vals,8),np.round(s[mode]['leave_one_family_out_range'][name],8))
assert results['all']['families']==30
(HERE/'scores.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')

# The only possible differences from E09P occur on repeated evidence.
from collections import Counter
moves=[r for r in repeated if r['removed']!=r['crowd']]
def benefit(r):
    y=labels[r['event']]
    return (r['crowd']-y)**2-(r['removed']-y)**2
families=sorted(set(r['family'] for r in repeated))
diag=dict(repeated=len(repeated),adjusted=len(moves),helped=sum(benefit(r)>0 for r in moves),
          hurt=sum(benefit(r)<0 for r in moves),families_adjusted=len({r['family'] for r in moves}),
          family_net_sign=dict(Counter(int(np.sign(sum(benefit(r) for r in moves if r['family']==f))) for f in families)))

# Sensitivity check under independent, exchangeable within-family strategy labels.
from itertools import product
import math
active=sorted({r['family'] for r in moves})
assert len(active)==6
totals=np.array([math.fsum(benefit(r) for r in moves if r['family']==f) for f in active])
denom=np.array([sum(r['family']==f for r in rows) for f in active])
signs=np.array(list(product((-1,1),repeat=len(active))))
for mode,v in [('family',totals/denom),('checkpoint',totals)]:
    obs=abs(v.sum())
    diag[mode+'_sign_flip_two_sided']=float(np.mean(abs(signs@v)>=obs-1e-14))
(HERE/'differences.json').write_text(json.dumps(diag,indent=2)+'\n')
