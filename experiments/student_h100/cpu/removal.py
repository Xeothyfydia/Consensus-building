"""CPU only. Read job 784 and 785 files locally on VM. No writes."""
from pathlib import Path
import csv,json
import numpy as np

root=Path.home()/'forecast-results'
meta={r['id']:r for r in csv.DictReader(open(Path(__file__).with_name('fresh.csv')))}
original=json.loads((root/'paired-2b-validation-v1/validation-records.json').read_text())
assert len(original)==len(meta)==499 and {r['id'] for r in original}==set(meta)
for model,expected in [('student',.001804489718614717),('base',-.02445402502164502)]:
    records=[x for i in range(0,462,16) for x in json.loads((root/f'sensitivity-2b-v1/remove/{model}-{i}.json').read_text())]
    removed={r['id']:r['probability'] for r in records}
    assert len(records)==len(removed)==462 and set(removed)<=meta.keys()
    used=[r for r in original if r['id'] in removed]
    assert all(r['family']==meta[r['id']]['family'] and removed[r['id']] is not None for r in used)
    loss=lambda r,p: ((r['crowd'] if p is None else p)-r['y'])**2
    effect=np.array([loss(r,removed[r['id']])-loss(r,r[model]) for r in used])
    assert abs(effect.mean()-expected)<1e-9
    print(model,'verified overall',effect.mean())
    for key in ['numbers','timeline']:
        tags=np.array([meta[r['id']][key] for r in used])
        families=np.array([r['family'] for r in used])
        for t in sorted(set(tags)):
            for omit in ([False,True] if t in ('new_measure','repeated') else [False]):
                keep=(tags==t)&((families!='brazil-elections-2026') if omit else True)
                names,ix,n=np.unique(families[keep],return_inverse=True,return_counts=True)
                if not len(n):continue
                sums=np.bincount(ix,weights=effect[keep])
                draws=np.random.default_rng(42).integers(len(n),size=(10000,len(n)))
                print(t,'ex-Brazil' if omit else 'all',sum(n),len(n),end=' ')
                for x,w in [(sums,n),(sums/n,np.ones_like(n))]:
                    boot=x[draws].sum(axis=1)/w[draws].sum(axis=1)
                    print(np.round([x.sum()/w.sum(),*np.quantile(boot,[.025,.975])],6),end=' ')
                print()
