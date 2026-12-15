"""Run with OPENBLAS_NUM_THREADS=1 python e09d.py from experiments/student_h100."""
import a40_e09c as e
import json, csv, tempfile, zipfile, contextlib, io
from pathlib import Path
import numpy as np

rows = e.prepare()
tags = {r['id']:r['numbers'] for r in csv.DictReader(open('cpu/fresh.csv'))}
answers = {}
with tempfile.TemporaryDirectory() as t, zipfile.ZipFile('e09c/e09c.zip') as z:
    e.OUT = Path(t)
    assert z.testzip() is None
    for name in z.namelist():
        assert Path(name).name == name
        (e.OUT/name).write_bytes(z.read(name))
    with contextlib.redirect_stdout(io.StringIO()):
        e.report()
    results = json.loads((e.OUT/'scores.json').read_text())
    assert results == json.loads(z.read('scores.json'))
    for n,b in enumerate(e.batches(rows)):
        for a in e.ARMS:
            for x in e.read(e.path(n,a),b):
                answers[x['id'],a] = x
pred = {k:x['p'] for k,x in answers.items()}
labels = json.loads((e.v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
br = 'brazil-elections-2026'
results["has_previous"] = e.score([r for r in rows if r["previous"]],pred,labels)
for domain in ['political','nonpolitical']:
    results[domain] = e.score([r for r in rows if r['domain']==domain],pred,labels)
for tag in ['new_measure','repeated']:
    results[tag+'_ex_br'] = e.score([r for r in rows if tags[r['id']]==tag and r['family']!=br],pred,labels)
for k,s in results.items():
    if k=='parsed': continue
    print(k,s['n'],s['families'],*[np.round(s[m]['gain95']['compare_vs_'+a],6).tolist()
          for a in ('control','crowd') for m in ('checkpoint','family')])
omit = {}
for f in sorted({r['family'] for r in rows}):
    s = e.score([r for r in rows if r['family']!=f],pred,labels)
    omit[f] = {m:{a:s[m]['gain95']['compare_vs_'+a][0] for a in ('control','crowd')} for m in ('checkpoint','family')}
for m in ('checkpoint','family'):
    for a in ('control','crowd'):
        vs = sorted((v[m][a],f) for f,v in omit.items())
        print(m,a,sum(x>0 for x,f in vs),vs[0],vs[-1])
sample = {}
for tag in ['first','repeated','new_measure']:
    for r in [x for x in rows if tags[x['id']]==tag][:3]:
        i = r['id']
        sample[i] = dict(tag=tag,answer=answers[i,'compare']['answer'])
        print(tag,i[-8:],sample[i]['answer'][:420])
Path('e09c/diagnostics.json').write_text(json.dumps(dict(scores=results,omit=omit,sample=sample),indent=2)+'\n')
