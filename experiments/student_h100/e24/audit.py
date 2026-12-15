"""Reproduce E24 aggregate scores and identify influential prompt changes."""
from pathlib import Path
import csv, hashlib, json, sys, zipfile
from statistics import mean
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
import a40_scope as s
cases=s.prepare()
z=zipfile.ZipFile(here/'e24.zip')
def load(name):
    return json.loads(z.read(name+'.json'))
m=load('manifest')
assert m['adapter']==s.HASHES and m['revision']==s.v.REV and m['model']==s.v.MODEL
assert m['prompts']==hashlib.sha256(json.dumps(cases,sort_keys=True).encode()).hexdigest()
pred={}
for model in ('base','student'):
    for n in range(30):
        batch=load(f'{model}-{n}')
        assert len(batch)==3
        for a in batch:
            r=cases[a['index']]
            key=(model,a['id'],a['arm'])
            assert key not in pred and key[1:]==(r['id'],r['arm'])
            assert s.v.parse(a['answer'],True)==a['probability'] is not None
            pred[key]=a
assert len(pred)==180
labels=json.loads((here.parent/'validation_labels_DO_NOT_PROMPT.json').read_text())
with open(here/'results.csv') as f:
    for res in csv.DictReader(f):
        model,arm=res['model'],res['arm']
        losses=[]
        for r in cases:
            if r['screen']!=res['group'] or r['arm']!=arm: continue
            a=pred[model,r['id'],arm]
            old=pred[model,r['id'],'control']['probability']
            p=a['probability']
            y=labels[r['event']]
            losses.append((p-y)**2)
            if abs(p-old)>.25:
                print(model,arm,a['index'],old,p,a['answer'][:450])
        assert len(losses)==int(res['parsed'])
        assert abs(mean(losses)-float(res['brier']))<1e-12
        assert abs(mean(losses)-load('scores')[res['group']][model+'_'+arm][arm])<1e-12
print('Verified 180 answers and 12 model scores')
