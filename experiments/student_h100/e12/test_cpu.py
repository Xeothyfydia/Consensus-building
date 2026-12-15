"""Run from this folder. Tests require NumPy, no model, GPU or VM paths."""
from pathlib import Path
import tempfile
import json
import probability as p

examples, rows, report = p.inputs()
assert p.fingerprint(examples)=='abccb3bfb6213fb9ad4f882fdc8a66271c8a9c56bfa26e8c05989e127cbe26d9'
assert p.fingerprint(rows)=='391add2e763f4e7e28ef19b4a5f047bf6ba56bb0117de460338b28abe7ded49e'
control,_,_=p.build()
for (msgs,t),(old,a) in zip(examples,control,strict=True):
    assert t==a.splitlines()[-1] and 'RATIONALE:' not in t
    assert old[0]==msgs[0]
    assert old[1]['content'].replace(p.LINE,'')==msgs[1]['content']
assert all(p.exact(r)==r for r in rows)
print('Matched all training labels and full-precision validation rows')
crowd = {r['checkpoint_id']:r['crowd_probability'] for r in rows}
identical=p.score(rows,crowd,crowd)
reference=json.loads((p.v.HERE/'validation_dec15/E19B.json').read_text())
for group,g in identical.items():
    for mode in ['checkpoint','family']:
        r=g['complete_only'][mode]
        assert r['gain95']['precision_control']==[0,0,0]
        assert abs(r['brier']['crowd']-reference[group]['complete_only'][mode]['brier']['crowd'])<1e-12
labels=json.loads((p.v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
oracle={r['checkpoint_id']:labels[r['event_key']] for r in rows}
assert p.score(rows,crowd,oracle)['all']['complete_only']['checkpoint']['gain95']['precision_control'][1]>0
missing=dict(crowd)
missing[rows[0]['checkpoint_id']]=None
m=p.score(rows,crowd,missing)['all']
assert m['parsed']==498 and m['crowd_fallback']==identical['all']['crowd_fallback']
assert m['complete_only']['family']['gain95']['precision_control']==[0,0,0]
with tempfile.TemporaryDirectory() as td:
    path=Path(td)/'manifest.json'
    p.lock(path,report)
    p.lock(path,report)
    try:
        p.lock(path,{})
    except AssertionError:
        pass
    else:
        raise RuntimeError('Changed manifest accepted')
print('Verified four cohort scores, paired sign, null effect, fallback and manifest guard')
