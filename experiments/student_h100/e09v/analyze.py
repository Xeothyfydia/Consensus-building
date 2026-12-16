"""CPU-only exploratory E09U replay. No inference."""
import csv, hashlib, json, re, sys, zipfile
from pathlib import Path
import numpy as np
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(OUT.parent))
import a40_e09u as u

def load():
    archive=OUT.parent/'e09u/e09u.zip'
    assert hashlib.sha256(archive.read_bytes()).hexdigest()=='1080e562403da0b6815a10e45befe7a45f3c929849915c69934f0886ba3f91ea'
    rows=u.prepare()
    pred,answers={},{}
    with zipfile.ZipFile(archive) as z:
        m=json.loads(z.read('manifest.json'))
        assert m['prompts']==u.digest(rows) and m['adapter']==u.HASHES and m['archive']==u.SHA
        assert m['code']==hashlib.sha256(Path(u.__file__).read_bytes()).hexdigest()
        assert json.loads(z.read('comparisons.json'))==json.loads(json.dumps([{k:v for k,v in r.items() if k!='variants'} for r in rows]))
        for i,b in enumerate(u.batches(rows)):
            for a in ('neutral','age'):
                for r,x in zip(b,json.loads(z.read(u.path(i,a).name)),strict=True):
                    assert x['id']==r['id'] and x['p']==u.v.parse(x['answer'],not x['cutoff']) and x['p'] is not None
                    pred[r['id'],a]=x['p']
                    answers[r['id'],a]=x['answer'].split('PROBABILITY:')[0].strip()
        saved=json.loads(z.read('scores.json'))
    assert len(pred)==648
    for r in rows:
        pred[r['id'],'full']=r['full']
    labels=json.loads((u.v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    changed=[r for r in rows if not r['repeated']]
    for k,g in dict(all=rows,changed=changed,repeated=[r for r in rows if r['repeated']],
                    new_measure=[r for r in rows if r['change']=='new_measure'],
                    changed_without_brazil=[r for r in changed if r['family']!='brazil-elections-2026']).items():
        actual=u.score(g,pred,labels)
        for mode in ('family','checkpoint'):
            for metric in ('brier','gain95'):
                for name,x in actual[mode][metric].items():
                    np.testing.assert_allclose(x,saved[k][mode][metric][name],rtol=0,atol=1e-12)
    return rows,pred,answers,labels

def save(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def stats(g):
    result=dict(n=len(g),families=len(set(x['family'] for x in g)))
    for a in ('full','neutral','age'):
        moves=np.array([x[a+'_gain'] for x in g])
        result[a]=dict(help=int(sum(moves>0)),hurt=int(sum(moves<0)),stay=int(sum(moves==0)),
                       mean_abs_pp=float(np.mean([x[a+'_pp'] for x in g])),gain=float(moves.mean()))
        if a!='age':
            result[a].update(reversed=sum(x[a+'_gain']>0 and x['age_gain']<0 for x in g),
                             erased=sum(x[a+'_gain']>0 and x['age_gain']==0 for x in g),
                             rescued=sum(x[a+'_gain']<0 and x['age_gain']>0 for x in g))
    fam,ix,n=np.unique([x['family'] for x in g],return_inverse=True,return_counts=True)
    draws=np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
    for key in ('pp_difference','gain_difference'):
        sums=np.bincount(ix,weights=[x[key] for x in g])
        for mode,v,w in [('family',sums/n,np.ones(len(n))),('checkpoint',sums,n)]:
            result[mode+'_'+key]=[float(v.sum()/w.sum()),*np.quantile((draws@v)/(draws@w),[.025,.975]).tolist()]
    return result

def regress(g,within=False,weight=True,age_key='days'):
    fam,ix,n=np.unique([x['family'] for x in g],return_inverse=True,return_counts=True)
    # Two slopes with an intercept, or within-family demeaning for a fixed effects sensitivity.
    X=np.array([[np.log2(1+x[age_key]),int(x['change']=='new_measure')] for x in g])
    names=['age_pp','neutral_pp','pp_difference','full_gain','neutral_gain','age_gain','gain_difference']
    Y=np.array([[x[k] for k in names] for x in g])
    cross=[]
    for i in range(len(n)):
        a,b=X[ix==i],Y[ix==i]
        if within:
            a,b=a-a.mean(0),b-b.mean(0)
        else:
            a=np.column_stack([a,np.ones(len(a))])
        cross.append(a.T@np.column_stack([a,b])/(n[i] if weight else 1))
    draws=np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
    agg=np.einsum('bf,fij->bij',np.vstack([np.ones(len(n)),draws]),cross)
    p=agg.shape[1]
    valid=np.linalg.matrix_rank(agg[:,:,:p])==p
    assert valid[0]
    beta=np.linalg.solve(agg[valid,:,:p],agg[valid,:,p:])
    out={'n':len(g),'families':len(n),'valid_draws':len(beta)-1}
    for j,key in enumerate(['log_age','new_measure']):
        out[key]={name:[float(beta[0,j,i]),*np.quantile(beta[1:,j,i],[.025,.975]).tolist()] for i,name in enumerate(names)}
    return out

def main():
    rows,pred,answers,labels=load()
    data=[]
    for i,r in enumerate(rows):
        k=r['id']
        c,y=r['crowd'],labels[r['event']]
        x=dict(index=i,id=k,family=r['family'],change=r['change'],days=min(r['ages_days']),
               oldest=max(r['ages_days']),crowd=c,y=y)
        for a in ('full','neutral','age'):
            p=pred[k,a]
            x[a]=p
            x[a+'_pp']=abs(p-c)*100
            x[a+'_gain']=(c-y)**2-(p-y)**2
            if a!='age':
                x[a+'_flip']=(p-c)*(pred[k,'age']-c)<0
            if a!='full':
                text=answers[k,a]
                x[a+'_elapsed']=bool(re.search(r'\b(?:\d+\s+days? (?:ago|old|since)|days? since (?:publication|release))\b',text,re.I))
                x[a+'_discount']=bool(re.search(r'\b(?:outdated|stale|too old|old evidence|too far to be a fresh|dated [a-z]+ \d+, so I give it limited weight)\b',text,re.I))
        x['pp_difference']=x['age_pp']-x['neutral_pp']
        x['gain_difference']=x['age_gain']-x['neutral_gain']
        data.append(x)
    save('cases.csv',data)
    review=[dict(index=x['index'],arm=a,rationale=answers[x['id'],a]) for x in data for a in ['neutral','age'] if x[a+'_discount'] or x[a+'_elapsed']]
    save('screen.csv',review)
    groups={'all':data,'changed':[x for x in data if x['change']!='repeated']}
    for name in ('new_measure','repeated'):
        groups[name]=[x for x in data if x['change']==name]
    for lo,hi in [(0,7),(7,30),(30,90),(90,365),(365,10000)]:
        groups[str(lo)]=[x for x in data if lo<=x['days']<hi]
    g=groups['new_measure']+groups['repeated']
    results=dict(groups={k:stats(v) for k,v in groups.items()},family=regress(g),
                 checkpoint=regress(g,weight=False),within=regress(g,True),
                 ex_brazil=regress([x for x in g if x['family']!='brazil-elections-2026']),
                 oldest=regress(g,age_key='oldest'))
    (OUT/'results.json').write_text(json.dumps(results,indent=2,allow_nan=False)+'\n')
    print('Verified E09U, 324 paired IDs, five score groups.')
if __name__=='__main__':
    main()
