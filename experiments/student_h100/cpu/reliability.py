"""E30. CPU-only diagnostic on original job 784 validation records."""
import json
from pathlib import Path
import numpy as np

def report(p,y):
    bins=np.minimum((10*p).astype(int),9)
    n=np.bincount(bins,minlength=10)
    means,rates=[np.bincount(bins,weights=t,minlength=10)/np.maximum(n,1) for t in (p,y)]
    rel=np.average((means-rates)**2,weights=n)
    res=np.average((rates-y.mean())**2,weights=n)
    unc=y.var()
    brier=np.mean((p-y)**2)
    grouped=rel-res+unc
    assert abs(grouped-np.mean((means[bins]-y)**2))<1e-10
    z=np.clip(p,1e-6,1-1e-6)
    x=np.column_stack([np.ones(len(p)),np.log(z/(1-z))])
    beta=np.zeros(2)
    for _ in range(100):
        q=np.exp(-np.logaddexp(0,-x@beta))
        grad=x.T@(q-y)
        if abs(grad).max()<1e-8:break
        beta-=np.linalg.solve(x.T@((q*(1-q))[:,None]*x),grad)
    else:raise ValueError('logistic diagnostic failed')
    return dict(brier=brier,ece=np.average(abs(means-rates),weights=n),bias=(p-y).mean(),
                intercept=beta[0],slope=beta[1],reliability=rel,resolution=res,uncertainty=unc,
                residual=brier-grouped,bins=[dict(index=int(i),count=int(n[i]),forecast=means[i],observed=rates[i]) for i in np.flatnonzero(n)])

def main():
    folder=Path.home()/'forecast-results/paired-2b-validation-v1'
    rows=json.loads((folder/'validation-records.json').read_text())
    assert len(rows)==len(set(r['id'] for r in rows))==499
    expected=dict(crowd=.163117,base=.204997,student=.161187,codex=.158957,q27=.179295)
    y=np.array([r['y'] for r in rows],float)
    fam,ix=np.unique([r['family'] for r in rows],return_inverse=True)
    assert len(fam)==33 and set(y)=={0,1}
    w=np.random.default_rng(42).multinomial(33,np.ones(33)/33,10000)
    denom=w@np.bincount(ix)
    stats,boot={},{}
    for name,value in expected.items():
        assert sum(r[name] is None for r in rows)==int(name=='base')
        p=np.array([r[name] if r[name] is not None else r['crowd'] for r in rows],float)
        assert np.all((p>=0)&(p<=1))
        s=stats[name]=report(p,y)
        assert abs(s['brier']-value)<5.01e-7
        diff=np.zeros((33,10))
        np.add.at(diff,(ix,np.minimum((p*10).astype(int),9)),p-y)
        boot[name]=np.abs(w@diff).sum(axis=1)/denom
        print(name,' '.join(f'{k}={v:.5f}' for k,v in s.items() if k!='bins'))
    for name in ('crowd','base','codex','q27'):
        a=stats[name]['ece']-stats['student']['ece']
        l,h=np.quantile(boot[name]-boot['student'],[.025,.975])
        print(f'Student ECE gain vs {name}: {a:+.6f} [{l:+.6f}, {h:+.6f}]')
        stats[name]['ece_minus_student_95']=[a,l,h]
    dest=folder/'e30-reliability.json'
    dest.write_text(json.dumps(stats,indent=2,allow_nan=False))
    print(dest)
if __name__=='__main__':main()
