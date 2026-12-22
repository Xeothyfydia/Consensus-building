"""Exploratory CPU replay. Run from experiments/student_h100 with NumPy."""
import csv, json, tempfile, zipfile
from pathlib import Path
from collections import Counter
import numpy as np
import a40_prompts as p

here = Path(__file__).resolve().parent
tags = {r['id']:r for r in csv.DictReader((here/'cpu/fresh.csv').open())}
assert len(tags)==499
rows = p.prepare()
pred = {}
with zipfile.ZipFile(here/'e09/e09.zip') as z, tempfile.TemporaryDirectory() as t:
    assert z.testzip() is None
    assert json.loads(z.read('manifest.json'))['prompts']==p.digest(rows)
    archived = json.loads(z.read('scores.json'))
    for n,batch in enumerate(p.batches(rows)):
        for m in p.MODELS:
            for a in p.ARMS:
                f = Path(t)/p.path(n,m,a).name
                f.write_bytes(z.read(f.name))
                for x in p.read(f,batch):
                    pred[x['id'],m,a] = x['p']
assert len(pred)==2736
common = [r for r in rows if all(pred[r['id'],m,a] is not None for m in p.MODELS for a in p.ARMS)]
assert len(common)==453
names = ['crowd','control','freshness','adaptive','control_fallback','new_only','control_on_updates']
def forecasts(r):
    i = r['id']
    assert tags[i]['family']==r['family']
    tag = tags[i]['numbers']
    update = tag in ('new_measure','GDP_revision')
    c = r['crowd']
    q = pred[i,'student','control']
    f = pred[i,'student','freshness']
    if f is None:
        f = c
    return [c,q,f,f if update else c,f if update else q,f if tag=='new_measure' else c,q if update else c]

values = {r['id']:forecasts(r) for r in rows}
labels = json.loads((here/'validation_labels_DO_NOT_PROMPT.json').read_text())
assert p.metrics(common,pred,labels)==archived['all']
def score(group):
    fam, ix, counts = np.unique([r['family'] for r in group],return_inverse=True,return_counts=True)
    losses = np.array([(np.array(values[r['id']])-labels[r['event']])**2 for r in group])
    sums = np.zeros((len(fam),len(names)))
    np.add.at(sums,ix,losses)
    draws = np.random.default_rng(42).multinomial(len(fam),np.full(len(fam),1/len(fam)),10000)
    result = dict(n=len(group),families=len(fam),tags=Counter(tags[r['id']]['numbers'] for r in group))
    for key,x,w in [('checkpoint',sums,counts),('family',sums/counts[:,None],np.ones(len(fam)))]:
        b = x.sum(0)/w.sum()
        boot = (draws@x)/(draws@w)[:,None]
        gains = {}
        for j in range(3,len(names)):
            for k in [0,1,2,6]:
                if j!=k:
                    gains[names[j]+'_vs_'+names[k]] = [b[k]-b[j],*np.quantile(boot[:,k]-boot[:,j],[.025,.975])]
        result[key] = dict(brier=dict(zip(names,b)),gain95=gains)
    return result

output = {}
for key,group in [('common',common),('without_brazil',[r for r in common if r['family']!='brazil-elections-2026']),
                  ('all_eligible',rows)]:
    s = output[key] = score(group)
    print(key,s['n'],s['families'],s['tags'])
    for mode in ('checkpoint','family'):
        print(mode,np.round(list(s[mode]['brier'].values()),6))
        for k,v in s[mode]['gain95'].items():
            if k.startswith('adaptive_'):
                print(k,np.round(v,6))
(here/'e09/e09b.json').write_text(json.dumps(output,indent=2)+'\n')
