"""Run from this directory after freezing forecasts."""
from packets import v, predictions
import json
import numpy as np

rows=list(map(json.loads,open('forecasts.jsonl')))
assert rows==predictions()
labels=json.load(open('../validation_labels_DO_NOT_PROMPT.json'))
ref=list(map(json.loads,open('../../prophethacks_validation/predictions.jsonl')))
byid={r['id']:r for r in ref}
assert len(ref)==len(byid)==499 and set(byid)=={r['id'] for r in rows}
arms=['withheld','teacher','crowd']
excluded={v[i]['family'] for i in [15,190,273,333,375,400]}
report={'excluded_families':sorted(excluded)}
for domain in ['overall','political','nonpolitical','sensitivity']:
    groups={}
    events=set()
    for r,p in zip(v,rows):
        c=byid[p['id']]
        assert c['event']==r['event_key'] and c['crowd']==r['crowd_probability'] and c['family']==r['family']
        if domain=='sensitivity':
            if r['family'] in excluded: continue
        elif domain not in ('overall',c['domain']): continue
        y=labels[c['event']]
        assert y in (0,1)
        events.add(c['event'])
        groups.setdefault(c['family'],[]).append([(q-y)**2 for q in (p['probability'],c['teacher'],c['crowd'])])
    sizes=np.array(list(map(len,groups.values())))
    sums=np.array([np.sum(g,axis=0) for g in groups.values()])
    idx=np.random.default_rng(42).integers(len(groups),size=(10000,len(groups)))
    for mode in ['checkpoint','family']:
        x,w=(sums,sizes) if mode=='checkpoint' else (sums/sizes[:,None],np.ones_like(sizes))
        b=x.sum(axis=0)/w.sum()
        boot=x[idx].sum(axis=1)/w[idx].sum(axis=1)[:,None]
        gain={arms[j]:[b[0]-b[j],*np.quantile(boot[:,0]-boot[:,j],[.025,.975])] for j in [1,2]}
        report[domain+'/'+mode]=dict(n=int(sizes.sum()),events=len(events),families=len(groups),brier=dict(zip(arms,b)),gain_vs_withheld=gain)
        print(domain,mode,sizes.sum(),len(groups),np.round(b,6),np.round(gain['teacher'],6))
assert np.allclose(list(report['overall/checkpoint']['brier'].values())[1:],[.158957,.163117],atol=1e-6)
with open('scores.json','w') as f: json.dump(report,f,indent=2,allow_nan=False)
