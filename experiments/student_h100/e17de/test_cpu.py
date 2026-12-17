"""No GPU. Synthetic archive, paired forecast routing, fallback and tamper checks."""
import json,tempfile,zipfile,hashlib
from pathlib import Path
import run as r
b=r.b
rows=r.prepare()
def records(p):
    return [dict(id=t['id'],answer=f'PROBABILITY: {p}',cutoff=False,p=p) for t in rows]
a=records(.2)
d=records(.8)
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/'test.zip'
    manifest=dict(code=b.sha(Path(b.__file__)),parser=b.sha(Path(r.v.__file__)),model=r.v.MODEL,revision=r.v.REV,weights=b.weights,arms=b.arms,gpu='NVIDIA A40',batch=6,sample=False,thinking=False,max_new_tokens=512,prompts=b.digest(b.prepare()))
    files={'manifest.json':manifest,**{k+'.json':a for k in b.arms}}
    frozen={k:hashlib.sha256(json.dumps(v).encode()).hexdigest() for k,v in files.items()}
    def write():
        with zipfile.ZipFile(f,'w') as z:
            for k,v in files.items():z.writestr(k,json.dumps(v))
            z.writestr('freeze.json',json.dumps(frozen))
            z.writestr('scores.json',json.dumps({'primary_all':{'n':149}}))
    write()
    assert r.source(rows,f)[0]==a
    files['A.json']=d
    write()
    try:r.source(rows,f)
    except AssertionError:pass
    else:raise AssertionError('changed A accepted')
y={x['id'].rsplit('@',1)[0]:1 for x in rows}
arms=r.assemble(rows,a,d)
report=r.score(rows,arms,y)
assert report['primary_all']['n']==149 and report['overlap_all']['n']==201
assert report['primary_full']['n']==46 and report['primary_removed']['n']==103
for c in ('primary','overlap'):
    for mode in ('checkpoint','family'):
        for route,sign in [('full',-1),('removed',1)]:
            s=report[c+'_'+route][mode]
            r.np.testing.assert_allclose(s['gain95']['E17D_vs_E17E'],sign*.6)
            assert abs(s['brier']['E09R']-.64)<1e-12
d[0].update(p=None,answer='',cutoff=True)
s=r.score(rows,r.assemble(rows,a,d),y)
assert sum(s[k+'_all']['behavior'][a]['cutoffs'] for k in ('primary','overlap') for a in ('E17D','E17E'))==1
print('Synthetic archive verification, tamper, routing, paired scoring and fallback checks passed')
