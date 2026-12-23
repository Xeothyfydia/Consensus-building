"""Rebuild the split index and family Brier tables offline from archived outputs."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
H = ROOT / 'experiments/student_h100'
sys.path.insert(0, str(H / 'weekend'))
import e17

if not __debug__:
    raise RuntimeError('Run without -O so integrity checks are enabled.')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--out', type=Path, default=ROOT / 'replay')
out = parser.parse_args().out
out.mkdir(exist_ok=True, parents=True)


def verified(z):
    assert z.testzip() is None
    for name, expected in json.loads(z.read('freeze.json')).items():
        assert hashlib.sha256(z.read(name)).hexdigest() == expected, name


def compare(a, b):
    if isinstance(b, dict):
        assert a.keys() == b.keys()
        for key in b:
            compare(a[key], b[key])
    elif isinstance(b, list):
        for x, y in zip(a, b, strict=True):
            compare(x, y)
    elif isinstance(b, str):
        assert a == b
    else:
        np.testing.assert_allclose(a, b, atol=1e-12, rtol=0)


# Reparse the frozen forecasts before looking up outcomes.
with ZipFile(H / 'final-results-v1/e17/e17.zip') as z:
    verified(z)
    rows = json.loads(gzip.decompress(z.read('blind.json.gz')))
    assert rows == json.load(gzip.open(H / 'weekend/blind.json.gz'))
    predictions = {}
    for arm in ('old', 'fresh'):
        answers = json.loads(z.read(arm + '.json'))
        e17.verify(rows, answers)
        predictions[arm] = {a['id']: a for a in answers}
    outcomes = json.loads((H / 'e17b/outcomes.json').read_text())
    locked = e17.score(rows, predictions, outcomes)
    compare(locked, json.loads(z.read('scores.json')))
print('Locked E17 reproduced', locked['primary']['family']['brier'])
(out / 'locked.json').write_text(json.dumps(locked, indent=2) + '\n')


def load_lines(path):
    with path.open() as f:
        return {r['checkpoint_id']: r for r in map(json.loads, f)}


source = ROOT / 'training_data/multi_checkpoint_teacher'
eligible = load_lines(H / 'fresh_teacher/revised/train.jsonl')
validation = pd.read_csv(H / 'e09v/cases.csv').set_index('id')
test = {r['id']: r for r in rows}
index = []
for split, path in [('train', source / 'train.jsonl'), ('validation', source / 'validation.jsonl'),
                    ('test', ROOT / 'research/test_enrichment/inventory.jsonl')]:
    for key, item in load_lines(path).items():
        if split == 'train' and key not in eligible:
            continue
        group = 'eligible'
        if split == 'validation':
            group = 'matched' if key in validation.index else 'other'
        if split == 'test':
            group = test[key]['cohort'] if key in test else 'first'
        index.append([split, group, key, key.rsplit('@', 1)[0], item['family']])
df = pd.DataFrame(index, columns=['split', 'group', 'id', 'event', 'family'])
assert df.id.is_unique and set(df[df.split == 'train'].id) == set(eligible)
assert df.split.value_counts().to_dict() == {'train': 2061, 'validation': 499, 'test': 443}
print(df.groupby(['split', 'group'])[['id','event','family']].nunique())
df.to_csv(out / 'checkpoints.csv', index=False)

# Full and removed validation arms were collected separately from the test arms.
with ZipFile(H / 'e09m/e09m.zip') as z:
    removed = {r['id']: r['p'] for f in z.namelist() if 'removed' in f and f.endswith('.json')
               for r in json.loads(z.read(f))}
assert set(removed) == set(validation.index)
validation['E09R'] = validation.full.where(validation.change != 'repeated', pd.Series(removed))
primary = pd.DataFrame([{**r, 'y': outcomes[r['id'].rsplit('@', 1)[0]]}
                        for r in rows if r['cohort'] == 'primary']).set_index('id')
with ZipFile(H / 'e17de/e17de.zip') as z:
    for key, name in [('full','E17D'), ('E09R','E09R')]:
        primary[key] = pd.Series({r['id']: r['p'] for r in json.loads(z.read(name+'.json'))})

arms = {}
for prefix, name in [('G', 'gemma'), ('Q', 'qwen')]:
    with ZipFile(H / ('weekend-results-v1/'+name+'-four.zip')) as outer:
        for key in [prefix+str(i) for i in range(1, 5)]:
            with ZipFile(io.BytesIO(outer.read(key+'/'+key+'.zip'))) as z:
                verified(z)
                arms[key] = json.loads(z.read('predictions.json'))
neutral, references = {}, {}
for i, condition in enumerate(('original','original_feedback','revised','revised_feedback'), 1):
    key = f'L{i}'
    directory = 'completed-dec21' if i%2 else 'llama-oakd-results'
    with ZipFile(H / directory / (key+'.zip')) as z:
        verified(z)
        assert json.loads(z.read('manifest.json'))['condition'] == condition
        assert json.loads(z.read('trained.json'))['steps'] == 387
        stored = json.loads(z.read('predictions.json'))
        references[key] = json.loads(z.read('scores.json'))
        arms[key] = {s: a['conservative'] for s,a in stored.items()}
        neutral[key] = {s: a['neutral'] for s,a in stored.items()}


def contrast(a,b,draw):
    """Resample the same families for all models and both strategies."""
    assert a.shape == b.shape and a.index.equals(b.index)
    x, y = a.to_numpy().mean(axis=1), b.to_numpy().mean(axis=1)
    gain = x-y
    boot = draw @ gain
    limits = np.quantile(boot,[.025,.975])
    pct = np.quantile(100*boot/(draw@x),[.025,.975])
    return [x.mean(),y.mean(),100*gain.mean()/x.mean(),
            int((a.values.mean(axis=0)>b.values.mean(axis=0)).sum()),
            gain.mean(),*limits,*pct,'yes' if limits[0]>0 or limits[1]<0 else 'no']


metrics = 'before after reduction_pct improved gain low high pct_low pct_high significant'.split()
scores, effects, comparisons, checks, individual = [], [], [], [], []
for split, v in [('validation', validation), ('test', primary)]:
    c = v.crowd
    n = v.family.nunique()
    w = np.random.default_rng(42).multinomial(n, np.full(n,1/n), 10000)/n
    assert set(v.index) == set(df[df.group == ('matched' if split=='validation' else 'primary')].id)
    for prompt, source in [('conservative', {'2B':None,**arms}),('neutral',neutral)]:
        loss = {}
        for key, records in source.items():
            loss[key,'crowd'] = ((c-v.y)**2).groupby(v.family).mean()
            for arm in ['full','E09R']:
                if key == '2B':
                    p = v[arm]
                    assert p.notna().all()
                else:
                    record = records[split][arm]
                    assert set(record) == set(v.index)
                    p = pd.Series({i:r['probability'] for i,r in record.items()},dtype=float)
                valid = int(p.notna().sum())
                p = p.fillna(c)
                assert p.between(0,1).all()
                for cap in range(6):
                    limit = .04*cap*c*(1-c)
                    prob = p.clip(c-limit,c+limit) if cap else p
                    label = arm + ('' if not cap else '_cap' if cap==5 else f'_cap{cap}')
                    err = (prob-v.y)**2
                    loss[key,label] = err.groupby(v.family).mean()
                    if key in references and cap in (0,5):
                        ref = references[key][split]
                        field = prompt+'_'+arm+('_cap5' if cap else '')
                        assert abs(loss[key,label].mean()-ref['family']['brier'][field]) < 1e-12
                        assert abs(err.mean()-ref['checkpoint']['brier'][field]) < 1e-12
                        assert valid == ref['behavior'][field]['parsed']
                        checks.append([split,prompt,key,label,len(v),valid,loss[key,label].mean(),err.mean()])
        table = pd.DataFrame(loss)
        for method in ['full','full_cap','E09R','E09R_cap']:
            t = table.xs(method,axis=1,level=1)
            pairs = [('Llama original',['L1'],['L2']),('Llama revised',['L3'],['L4']),
                     ('Llama both',['L1','L3'],['L2','L4'])]
            if prompt=='conservative':
                pairs.append(('All matched',[m+i for m in 'GQL' for i in '13'],
                              [m+i for m in 'GQL' for i in '24']))
            for group,kd,oakd in pairs:
                comparisons.append([split,prompt,group,method,*contrast(t[kd],t[oakd],w)])
        if prompt=='neutral':
            continue
        if split == 'validation':
            # Check Monte Carlo sensitivity of three intervals close to zero.
            q = table.xs('E09R',axis=1,level=1)
            gains = np.column_stack([(q-table.xs('E09R_cap',axis=1,level=1)).mean(axis=1),
                                     q.L3-q.L4,(q.L1-q.L2+q.L3-q.L4)/2])
            rng = np.random.default_rng(42)
            draws = np.vstack([rng.multinomial(n,[1/n]*n,10000)@gains/n for _ in range(20)])
            bounds = np.quantile(draws,[.025,.975],axis=0).T
            pd.DataFrame(bounds,columns=['low','high'],index=['Gated 5 pp vs gated',
                         'Gated L4 vs L3','Gated Llama OAKD vs KD']).to_csv(
                         out/'sensitivity200k.csv',index_label='validation')
        assert len(source)==13
        scores.append(table.mean().unstack().assign(split=split))
        tests = [('full','E09R'),('crowd','full'),('crowd','E09R')]
        for i in range(1,6):
            suffix = '_cap' if i==5 else f'_cap{i}'
            tests.extend([('full','full'+suffix),('full'+suffix,'E09R'+suffix),
                          ('E09R','E09R'+suffix),('full','E09R'+suffix),('crowd','E09R'+suffix)])
            if i<5:
                tests.append(('E09R_cap','E09R'+suffix))
        for base,method in tests:
            a,b = [table.xs(k,axis=1,level=1) for k in (base,method)]
            effects.append([split,base,method,*contrast(a,b,w)])
            for key in a:
                individual.append([split,key,base,method,*contrast(a[[key]],b[[key]],w)])
pd.concat(scores).to_csv(out/'models.csv',index_label='configuration')
pd.DataFrame(effects,columns=['split','baseline','method',*metrics]).to_csv(out/'effects.csv',index=False)
pd.DataFrame(individual,columns=['split','model','baseline','method',*metrics]).to_csv(out/'individual.csv',index=False)
pd.DataFrame(comparisons,columns=['split','prompt','group','method',*metrics]).to_csv(out/'kd.csv',index=False)
pd.DataFrame(checks,columns='split prompt model method n parsed family checkpoint'.split()).to_csv(out/'llama.csv',index=False)
