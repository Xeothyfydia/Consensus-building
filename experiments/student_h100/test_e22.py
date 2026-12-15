import tempfile, contextlib, io
import a40_numbers as a
from sensitivity import variant
import json,zipfile,re
from pathlib import Path
rows=a.prepare()
assert len(rows)==456 and len(set(r['family'] for r in rows))==32
assert sum(r['overlap'] for r in rows)==114
original={r['checkpoint_id']:a.exact(r) for r in a.v.load_rows(a.v.DATA/'inputs.jsonl.gz','validation')}
for r in rows:
    data=r['variants']
    assert variant([original[r['id']]],'remove')[0]['messages']==data['removed']
    full,masked=[data[k][1]['content'] for k in ('full','masked')]
    assert full!=masked and '[MASK]' in masked
    for pattern in [r'https?://\S+',r'\d{4}-\d\d-\d\d',r'crowd probability (?:for Yes )?is [\d.]+']:
        assert re.findall(pattern,full)==re.findall(pattern,masked)
with tempfile.TemporaryDirectory() as tmp:
    a.OUT=Path(tmp)
    a.v.save(a.OUT/'manifest.json',dict(prompts=a.digest(rows)))
    for n,batch in enumerate(a.batches(rows)):
        for model in a.MODELS:
            for arm in a.ARMS:
                rec=[]
                for r in batch:
                    cutoff=n==0 and model=='base' and arm=='removed'
                    p=.5 if model=='student' and arm=='masked' else r['crowd']
                    rec.append(dict(id=r['id'],answer=f'PROBABILITY: {p}',cutoff=cutoff,p=None if cutoff else p))
                a.v.save(a.path(n,model,arm),rec)
    with contextlib.redirect_stdout(io.StringIO()):
        a.report()
    summary=json.loads((a.OUT/'scores.json').read_text())
    assert summary['all']['n']==454 and summary['parsed']['base_removed']==454
    for mode in ['checkpoint','family']:
        b=summary['all'][mode]
        assert b['gain95']['base_full_vs_masked']==[0,0,0]
        assert b['gain95']['student_full_vs_masked'][0]>0
        assert b['gain95']['student_minus_base_effect']==b['gain95']['student_full_vs_masked']
    assert len(zipfile.ZipFile(a.OUT/'e22.zip').namelist())==464
print('E22 CPU checks passed')
