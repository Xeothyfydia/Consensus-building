"""E20. Run --fit /path/to/c71f235/training_data before validation, or use committed fit."""
import argparse, gzip, json, hashlib, subprocess
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
DATA=HERE.parents[1]/'teacher_cpu_preflight'
FIT=HERE/'e20_fit.json'
def rows(path):
    with gzip.open(path,'rt') as f:
        return list(map(json.loads,f))
def design(group):
    p=np.array([r['crowd_probability'] for r in group])
    assert np.all((p>0)&(p<1))
    return np.column_stack((np.ones(len(p)),np.log(p/(1-p))))
def sigmoid(x):
    return np.exp(-np.logaddexp(0,-x))
def training():
    root=DATA/'training_quality'
    exclude=set(json.loads((root/'verification.json').read_text())['train_ids_to_exclude_for_strict_family_holdout'])
    group=[r for r in rows(root/'train.jsonl.gz') if r['checkpoint_id'] not in exclude]
    assert len(exclude)==10 and len(group)==len(set(r['checkpoint_id'] for r in group))==2061
    assert all(r['split']=='train' for r in group)
    return group
def fingerprint(g):
    return hashlib.sha256(json.dumps([[r[k] for k in ('checkpoint_id','family','event_key','crowd_probability')] for r in g]).encode()).hexdigest()
def fit(data):
    g=training()
    events={r['event_key'] for r in g}
    labels={r['event_key']:r['label'] for r in json.loads((data/'simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json').read_text()) if r['event_key'] in events}
    for name in ['expansion','validation_extension']:
        for k,v in json.loads((data/f'multi_checkpoint_v1/{name}_labels_DO_NOT_PROMPT.json').read_text()).items():
            if k in events:
                labels[k]=float(v['outcome_prices'][v['outcomes'].index('Yes')])
    assert set(labels)==events and set(labels.values())<={0,1}
    y=np.array([labels[r['event_key']] for r in g])
    X=design(g)
    beta=np.array([0.,1.])
    for _ in range(50):
        p=sigmoid(X@beta)
        grad=X.T@(p-y)
        if np.max(np.abs(grad))<1e-8: break
        beta-=np.linalg.solve(X.T@((p*(1-p))[:,None]*X),grad)
    else: raise RuntimeError('fit did not converge')
    return dict(source='c71f2357ad7a64c907a6acd42aecec8f83bb66ed',train_sha256=fingerprint(g),
                n=len(g),events=len(events),families=len(set(r['family'] for r in g)),beta=beta.round(12).tolist())
def validation():
    train=training()
    fit_data=json.loads(FIT.read_text())
    assert fit_data['train_sha256']==fingerprint(train)
    g=[r for r in rows(DATA/'inputs.jsonl.gz') if r['split']=='validation']
    assert len(g)==len({r['checkpoint_id'] for r in g})==499
    for k in ('family','event_key','checkpoint_id'):
        assert not {r[k] for r in g}&{r[k] for r in train}
    calibrated=sigmoid(design(g)@fit_data['beta'])
    labels=json.loads((HERE.parent/'validation_labels_DO_NOT_PROMPT.json').read_text())
    y=np.array([labels[r['event_key']] for r in g])
    crowd=np.array([r['crowd_probability'] for r in g])
    folder=Path.home()/'forecast-results/paired-2b-validation-v1'
    records=[]
    for i in range(0,499,16):
        file=f'student-{i}.json'
        raw=(folder/file).read_bytes() if folder.is_dir() else subprocess.check_output(['git','show','c426dc2f1b2ef300f8caaddcdfc2255dce638725:experiments/student_h100/reproducibility-v1/validation/'+file])
        records.extend(json.loads(raw))
    assert [r['id'] for r in records]==[r['checkpoint_id'] for r in g]
    student=np.array([r['probability'] for r in records])
    assert np.all((student>=0)&(student<=1))
    losses=(np.column_stack([crowd,calibrated,student])-y[:,None])**2
    assert np.allclose(losses.mean(0)[[0,2]],[.163117,.161187],atol=5.01e-7,rtol=0)
    return g,losses
def score(g,losses):
    print('subset unit N events families | crowd logistic student | crowd-logistic [95%] | logistic-student [95%]')
    for subset in ['all','outsideBrazil','political','nonpolitical']:
        mask=np.array([subset=='all' or (subset=='outsideBrazil' and r['family']!='brazil-elections-2026') or subset==r['domain'] for r in g])
        f,e=[np.array([r[k] for r in g])[mask] for k in ('family','event_key')]
        families,idx=np.unique(f,return_inverse=True)
        events,ei,counts=np.unique(e,return_inverse=True,return_counts=True)
        assert len(set(zip(f,e)))==len(events)
        n=len(families)
        w=np.random.default_rng(42).multinomial(n,np.full(n,1/n),10000)
        for unit,weights in [('checkpoint',np.ones(len(f))),('event',1/counts[ei]),('family',1/np.bincount(idx)[idx])]:
            totals=np.stack([np.bincount(idx,weights=weights*l) for l in losses[mask].T],axis=1)
            size=np.bincount(idx,weights=weights)
            avg=totals.sum(0)/size.sum()
            reps=w@totals/(w@size)[:,None]
            print(subset,unit,len(f),len(events),n,'|',*(f'{x:.6f}' for x in avg),end='')
            for j in range(2):
                lo,hi=np.quantile(reps[:,j]-reps[:,j+1],[.025,.975])
                print(f' | {avg[j]-avg[j+1]:+.6f} [{lo:+.6f},{hi:+.6f}]',end='')
            print()
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--fit',type=Path)
    args=parser.parse_args()
    if args.fit: print(json.dumps(fit(args.fit),indent=2))
    else: score(*validation())
