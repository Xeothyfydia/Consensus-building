"""CPU-only exploratory analysis of the frozen E09I archive."""
from pathlib import Path
from decimal import Decimal
import sys,json,csv,zipfile,hashlib
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import a40_e09i as e

def write(name,obj):
    (here/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')

def table(name,data):
    with (here/name).open('w') as stream:
        w=csv.DictWriter(stream,fieldnames=data[0],lineterminator='\n')
        w.writeheader()
        w.writerows(data)

rows=e.prepare()
archive=e.v.HERE/'e09i/e09i.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest()=='fc48c72be035666237bb4c89df7d89b08c2d2dfd48748137c28d43ae2a3ff4e6'
pred={}
with zipfile.ZipFile(archive) as z:
    meta=json.loads(z.read('manifest.json'))
    assert meta['prompts']==e.digest(rows) and meta['adapter']==e.HASHES
    assert meta['code']==hashlib.sha256(Path(e.__file__).read_bytes()).hexdigest()
    scores=json.loads(z.read('scores.json'))
    for n,batch in enumerate(e.batches(rows)):
        for arm in e.arms(batch):
            for r,x in zip(batch,json.loads(z.read(e.path(n,arm).name)),strict=True):
                assert x['id']==r['id'] and x['p'] is not None and e.v.parse(x['answer'],not x['cutoff'])==x['p']
                pred[r['id'],arm]=x['p']
assert len(pred)==1075
labels=json.loads((e.v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
for r in rows:
    if r['repeated']:pred[r['id'],'D']=pred[r['id'],'B']
    r['y']=labels[r['event']]
    for arm in 'ABCD':r[arm]=pred[r['id'],arm]
    r['gate']=r['crowd'] if r['repeated'] else r['A']
    r['new_gate']=r['A'] if r['change']=='new_measure' else r['crowd']

def split(g):
    return {'changed':[r for r in g if not r['repeated']],'repeated':[r for r in g if r['repeated']]}
changed=split(rows)['changed']
no_br=[r for r in rows if r['family']!='brazil-elections-2026']
for k,g in dict(all=rows,**split(rows),new_measure=[r for r in rows if r['change']=='new_measure'],
                changed_without_brazil=split(no_br)['changed'],paired_changed=changed).items():
    check=e.score(g,pred,labels)
    for mode in ['checkpoint','family']:
        for key,val in check[mode]['brier'].items():
            assert abs(val-scores[k][mode]['brier'][key])<1e-12
        for key,val in check[mode]['gain95'].items():
            assert np.allclose(val,scores[k][mode]['gain95'][key],rtol=0,atol=1e-12)
print('Verified all 1075 forecasts and all six E09I tables')

def gain(r,a):
    return (r['crowd']-r['y'])**2-(r[a]-r['y'])**2

def mean(v):
    return float(np.mean(v)) if len(v) else None

def stats(g,a):
    good=[r for r in g if gain(r,a)>0]
    bad=[r for r in g if gain(r,a)<0]
    moved=len(good)+len(bad)
    def size(s):return mean([100*abs(r[a]-r['crowd']) for r in s])
    return dict(n=len(g),families=len({r['family'] for r in g}),moved=moved,unchanged=len(g)-moved,
                adjustment_rate=moved/len(g) if g else None,helped=len(good),hurt=len(bad),
                hurt_rate=len(bad)/moved if moved else None,help_pp=size(good),hurt_pp=size(bad),
                mean_help=mean([gain(r,a) for r in good]),mean_cost=mean([-gain(r,a) for r in bad]),
                total_help=sum(gain(r,a) for r in good),total_cost=sum(-gain(r,a) for r in bad),
                net=mean([gain(r,a) for r in g]))

def tags(r,a):
    p,c=map(lambda v:Decimal(str(v)),[r[a],r['crowd']])
    d=100*abs(p-c)
    tags=['all',r['domain']]
    if d:
        tags+=['up' if p>c else 'down','under1' if d<1 else '1to3' if d<=3 else 'over3',
               'away' if abs(p-Decimal('.5'))>abs(c-Decimal('.5')) else
               'toward' if abs(p-Decimal('.5'))<abs(c-Decimal('.5')) else 'equal_distance']
    return tags

out=[]
for k,g in split(rows).items():
    for a in 'ABCD':
        for t in ['all','political','nonpolitical','up','down','away','toward','equal_distance','under1','1to3','over3']:
            rec=stats([r for r in g if t in tags(r,a)],a)
            out.append(dict(group=k,arm=a,subset=t,**rec))
            if t=='all' and a in 'AB':print(k,a,rec)
table('E09S.csv',out)

def draws(n):
    return np.random.default_rng(42).multinomial(n,np.full(n,1/n),10000)

def ci(x):
    x=x[np.isfinite(x)]
    return [float(x[0]),*np.quantile(x[1:],[.025,.975]).tolist()]

def ratio(s,n,w):
    weights=np.vstack([np.ones(len(n)),w])
    denom=weights@n
    return np.divide(weights@s,denom,out=np.full(len(denom),np.nan),where=denom>0)

def families(g):return sorted(set(r['family'] for r in g))

def by_fam(g,fs):
    return [[r for r in g if r['family']==f] for f in fs]

def policy(g):
    fs=families(g)
    blocks=by_fam(g,fs)
    n=np.array(list(map(len,blocks)))
    w=draws(len(fs))
    result=dict(n=len(g),families=len(fs))
    for mode in ['family','checkpoint']:
        b={}
        for a in ['crowd','A','B','gate','new_gate']:
            s=np.array([sum((r[a]-r['y'])**2 for r in block) for block in blocks])
            b[a]=ratio(s,n,w) if mode=='checkpoint' else ratio(s/n,np.ones_like(n),w)
        result[mode]=dict(brier={a:x[0] for a,x in b.items()},
                          gain95={a+'_vs_'+base:ci(b[base]-b[a]) for a in ['gate','new_gate'] for base in ['crowd','A','B']})
    return result

p={'all':policy(rows),'without_brazil':policy(no_br)}
print('P',p['all'])
write('E09P.json',p)

def interaction(g,shared):
    groups=split(g)
    fs=sorted(set.intersection(*(set(families(v)) for v in groups.values()))) if shared else families(g)
    w=draws(len(fs))
    result={'families':len(fs)}
    for mode in ['family','checkpoint']:
        samples={}
        for key,grp in groups.items():
            blocks=by_fam(grp,fs)
            def series(fun,cond=lambda r:True):
                vals=[[fun(r) for r in block if cond(r)] for block in blocks]
                s=np.array(list(map(sum,vals)),float)
                n=np.array(list(map(len,vals)))
                if mode=='family':
                    s=s/np.maximum(n,1)
                    n=(n>0).astype(float)
                return ratio(s,n,w)
            samples[key]={'A_gain':series(lambda r:gain(r,'A')),
                          'history_minus_current':series(lambda r:gain(r,'B')-gain(r,'A')),
                          'A_moves':series(lambda r:r['A']!=r['crowd']),
                          'A_hurt_given_move':series(lambda r:gain(r,'A')<0,lambda r:r['A']!=r['crowd']),
                          'B_hurt_given_move':series(lambda r:gain(r,'B')<0,lambda r:r['B']!=r['crowd'])}
        result[mode]={name:{**{k:ci(v[name]) for k,v in samples.items()},
                       'changed_minus_repeated':ci(samples['changed'][name]-samples['repeated'][name])}
                      for name in samples['changed']}
    return result
q={key:interaction(g,shared) for key,g,shared in [('all',rows,False),('shared',rows,True),('shared_no_brazil',no_br,True)]}
write('E09Q.json',q)
for key,v in q.items():
    print(key,v['families'])
    for m in ['family','checkpoint']:print(m,{k:np.round(x['changed_minus_repeated'],5).tolist() for k,x in v[m].items()})
print(q['all']['checkpoint']['A_hurt_given_move'],q['all']['checkpoint']['B_hurt_given_move'])
def avg(g,func):
    return mean([func(r) for r in g])
def summary(g):
    return dict(n=len(g),A=avg(g,lambda r:gain(r,'A')),B=avg(g,lambda r:gain(r,'B')),
                history_gain=avg(g,lambda r:gain(r,'B')-gain(r,'A')),
                relevance=avg(g,lambda r:gain(r,'B')-gain(r,'C')))
def equal(g):
    a=[summary(block) for block in by_fam(g,families(g))]
    return {k:mean([x[k] for x in a]) for k in ['A','B','history_gain','relevance']}
out=[]
for key,g in split(rows).items():
    for f in families(g):
        block=[r for r in g if r['family']==f]
        rest=[r for r in g if r['family']!=f]
        out.append(dict(group=key,family=f,**summary(block),
                        **{'without_checkpoint_'+k:v for k,v in summary(rest).items()},
                        **{'without_family_'+k:v for k,v in equal(rest).items()}))
    for k in ['history_gain','A']:
        vals=[x[k] for x in out if x['group']==key]
        print(key,k,'wins ties losses',sum(x>0 for x in vals),vals.count(0),sum(x<0 for x in vals))
        for mode in ['checkpoint','family']:
            v=[(x['without_'+mode+'_'+k],x['family']) for x in out if x['group']==key]
            print(mode,min(v),max(v))
table('E09IB.csv',out)
cats=[]
for group,g in split(rows).items():
    for category,subset in [('political',[r for r in g if r['domain']=='political']),
                             ('nonpolitical',[r for r in g if r['domain']=='nonpolitical']),
                             ('GDP',[r for r in g if '-gdp-' in r['family']])]:
        if subset:cats.append(dict(group=group,category=category,families=len(families(subset)),**summary(subset),
                                   **{'family_'+k:v for k,v in equal(subset).items()}))
table('categories.csv',cats)
