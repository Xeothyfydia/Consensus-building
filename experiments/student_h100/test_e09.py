import tempfile, contextlib, io
import a40_prompts as a
from a40_numbers import exact
import json,zipfile
from pathlib import Path
rows=a.prepare()
assert len(rows)==456 and len(set(r['family'] for r in rows))==32
assert sum(r['overlap'] for r in rows)==114
original={r['checkpoint_id']:exact(r) for r in a.v.load_rows(a.v.DATA/'inputs.jsonl.gz','validation')}
for r in rows:
    data=r['variants']
    assert data['control']==original[r['id']]['messages']
    for arm,note in a.NOTES.items():
        system,user=data[arm]
        assert user['content'].count(note)==1
        assert [system,dict(user,content=user['content'].replace('\n\n'+note,''))]==data['control']
assert len({r['event'] for r in rows if r['first']})==sum(r['first'] for r in rows)>0
with tempfile.TemporaryDirectory() as tmp:
    a.OUT=Path(tmp)
    a.v.save(a.OUT/'manifest.json',dict(prompts=a.digest(rows)))
    for n,batch in enumerate(a.batches(rows)):
        for model in a.MODELS:
            for arm in a.ARMS:
                rec=[]
                for r in batch:
                    cutoff=n==0 and model=='base' and arm=='freshness'
                    p=.5 if model=='student' and arm=='quantity' else r['crowd']
                    rec.append(dict(id=r['id'],answer=f'PROBABILITY: {p}',cutoff=cutoff,p=None if cutoff else p))
                a.v.save(a.path(n,model,arm),rec)
    with contextlib.redirect_stdout(io.StringIO()):
        a.report()
    summary=json.loads((a.OUT/'scores.json').read_text())
    assert summary['all']['n']==454 and summary['parsed']['base_freshness']==454
    for mode in ['checkpoint','family']:
        b=summary['all'][mode]
        assert b['gain95']['base_quantity_vs_control']==[0,0,0]
        assert b['gain95']['student_quantity_vs_control'][0]<0
        assert b['gain95']['student_quantity_vs_crowd']==b['gain95']['student_quantity_vs_control']
    assert len(zipfile.ZipFile(a.OUT/'e09.zip').namelist())==464
print('E09 CPU checks passed')
