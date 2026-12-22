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
for key in ['L1','L3']:
    with ZipFile(H / ('completed-dec21/'+key+'.zip')) as z:
        verified(z)
        arms[key] = {s: a['conservative'] for s,a in json.loads(z.read('predictions.json')).items()}

scores, effects = [], []
for split, v in [('validation', validation), ('test', primary)]:
    c = v.crowd
    limit = .2*c*(1-c)
    loss = {}
    assert set(v.index) == set(df[df.group == ('matched' if split=='validation' else 'primary')].id)
    for key in ['2B'] + list(arms):
        for arm in ['full','E09R']:
            if key == '2B':
                p = v[arm]
                assert p.notna().all()
            else:
                record = arms[key][split][arm]
                assert set(record) == set(v.index)
                p = pd.Series({i: r['probability'] for i,r in record.items()}, dtype=float).fillna(c)
            assert p.between(0, 1).all()
            for label, prob in [('crowd', c), (arm, p), (arm+'_cap', p.clip(c-limit, c+limit))]:
                loss[key,label] = ((prob-v.y)**2).groupby(v.family).mean()
    table = pd.DataFrame(loss)
    scores.append(table.mean().unstack().assign(split=split))
    n = len(table)
    w = np.random.default_rng(42).multinomial(n, np.full(n,1/n), 10000)/n
    for base, method in [('full','E09R'), ('E09R','E09R_cap'), ('full','E09R_cap')]:
        a, b = [table.xs(k, axis=1, level=1) for k in (base,method)]
        diff = a-b
        gain = diff.mean(axis=1)
        bounds = np.quantile(w@gain.values, [.025,.975])
        effects.append([split,base,method,a.values.mean(),b.values.mean(),100*gain.mean()/a.values.mean(),
                        (diff.mean()>0).sum(),gain.mean(),*bounds])
results = pd.concat(scores)
results.to_csv(out/'models.csv',index_label='configuration')
effects = pd.DataFrame(effects, columns='split baseline method before after reduction_pct improved gain low high'.split())
print(effects.to_string(index=False))
effects.to_csv(out/'effects.csv',index=False)
