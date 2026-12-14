"""E30 archive check and E33 paired agreement. Run with NumPy and c426dc2 available."""
import csv
from calibration import HERE, DATA, rows, json, np, subprocess
from reliability import report

def inputs():
    g=[r for r in rows(DATA/'inputs.jsonl.gz') if r['split']=='validation']
    keys=[r['checkpoint_id'] for r in g]
    codex={r['id']:r for r in map(json.loads,(HERE.parents[1]/'prophethacks_validation/predictions.jsonl').read_text().splitlines())}
    assert set(codex)==set(keys) and len(set(keys))==len(keys)==499
    assert all((codex[k]['crowd'],codex[k]['event'],codex[k]['family'])==
               (r['crowd_probability'],r['event_key'],r['family']) for k,r in zip(keys,g))
    labels=json.loads((HERE.parent/'validation_labels_DO_NOT_PROMPT.json').read_text())
    y=np.array([labels[r['event_key']] for r in g],float)
    c=np.array([r['crowd_probability'] for r in g])
    p=dict(crowd=c,codex=np.array([codex[k]['teacher'] for k in keys]))
    for m in ('base','student'):
        rec=[a for i in range(0,499,16) for a in json.loads(subprocess.check_output(['git','show',
            f'c426dc2f1b2ef300f8caaddcdfc2255dce638725:experiments/student_h100/reproducibility-v1/validation/{m}-{i}.json']))]
        assert [a['id'] for a in rec]==keys
        ok=np.array([a['probability'] is not None for a in rec])
        assert ok.sum()==(498 if m=='base' else 499)
        if m=='base': parsed=ok
        p[m]=np.array([a['probability'] if valid else q for a,q,valid in zip(rec,c,ok)])
    return g,y,p,parsed

def clusters(f):
    names,ix=np.unique(f,return_inverse=True)
    n=len(names)
    return np.random.default_rng(42).multinomial(n,np.ones(n)/n,10000),ix

def check(p,y,f):
    w,i=clusters(f)
    ref={r['model']:r for r in csv.DictReader((HERE/'e30_vm.csv').open())}
    boot={}
    for name,v in p.items():
        for k,val in report(v,y).items():
            if k!='bins': assert f'{val:.5f}'==ref[name][k],(name,k,val)
        err=np.zeros((w.shape[1],10))
        np.add.at(err,(i,np.minimum((10*v).astype(int),9)),v-y)
        boot[name]=np.abs(w@err).sum(1)/(w@np.bincount(i))
    for m in ['crowd','base','codex']:
        est=report(p[m],y)['ece']-report(p['student'],y)['ece']
        for k,v in zip(['ece_minus_student','low95','high95'],[est,*np.quantile(boot[m]-boot['student'],[.025,.975])]):
            assert f'{v:.6f}'==ref[m][k]
    print('E30 verified against VM rounding for crowd, base, student and Codex.')

def main():
    g,y,p,parsed=inputs()
    f=np.array([r['family'] for r in g])
    dom=np.array([r['domain'] for r in g])
    check(p,y,f)
    c,t=p['crowd'],p['codex']
    b,s=p['base'],p['student']
    for name,mask in [('all',np.ones(499,bool)),('parsed',parsed),('political',dom=='political'),
                      ('nonpolitical',dom=='nonpolitical'),('outsideBrazil',f!='brazil-elections-2026')]:
        w,i=clusters(f[mask])
        print(name,mask.sum(),w.shape[1],'families')
        def stats(label,x):
            v=x[mask]
            total=np.bincount(i,weights=v)
            counts=np.bincount(i)
            print(label,*np.round([v.mean(),*np.quantile((w@total)/(w@counts),[.025,.975])],5))
        sign=lambda v:np.sign(v-c)
        for m,v in [('base',b),('student',s)]:
            stats(m+' agreement',sign(v)==sign(t))
            stats(m+' MAE pp',100*abs(v-t))
            moved=mask&(t!=c)&(v!=c)
            print('both moved, same direction, adjustment Pearson',moved.sum(),sum(moved&(sign(v)==sign(t))),
                  round(np.corrcoef((v-c)[mask],(t-c)[mask])[0,1],4))
        stats('crowd MAE pp',100*abs(c-t))
        stats('student minus crowd MAE pp',100*(abs(s-t)-abs(c-t)))
        common=mask&parsed&(t!=c)&(b!=c)&(s!=c)
        print('all three moved, base agrees, student agrees',common.sum(),sum(common&(sign(t)==sign(b))),sum(common&(sign(t)==sign(s))))
        stats('student minus base agreement',(sign(s)==sign(t)).astype(float)-(sign(b)==sign(t)))
        stats('MAE reduction pp',100*(abs(b-t)-abs(s-t)))
        outcome=lambda v:np.sign((c-y)**2-(v-y)**2)
        print('teacher rows / student columns: helped held hurt')
        for a in [1,0,-1]: print(*[sum(mask&(outcome(t)==a)&(outcome(s)==j)) for j in [1,0,-1]])
    stats_mask=abs(t-c)>=.01-1e-10
    print('Teacher moved >=1pp',stats_mask.sum())
    for v in (b,s):
        print('same, held, opposite',*[sum(stats_mask&(sign(v)*sign(t)==k)) for k in (1,0,-1)])
if __name__=='__main__':main()
