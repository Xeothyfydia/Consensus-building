"""E26. Paired endpoint stress test, no labels. Separate from jobs 784/785."""
import copy
import hashlib
import json
import re
from pathlib import Path
from statistics import mean, median

import validate as v
from sensitivity import variant, DEST

ROOT = v.ROOT / 'endpoints-2b-v1'
PATTERN = r'(the crowd probability is |The crowd probability for Yes is )(\d\.\d{3})'


def inputs(rows):
    result = []
    for row in rows:
        quotes = re.findall(PATTERN, row['messages'][1]['content'])
        assert len(quotes) == 2 and quotes[0][1] == quotes[1][1]
        q = float(quotes[0][1])
        if .05 < q < .95:
            continue
        upper = q >= .95
        exact = variant([row], 'up' if upper else 'down')[0]
        near = copy.deepcopy(exact)
        text = exact['messages'][1]['content']
        assert [p for _, p in re.findall(PATTERN, text)] == ['1.000' if upper else '0.000']*2
        near['messages'][1]['content'] = re.sub(PATTERN,
            lambda m: m[1]+('0.999' if upper else '0.001'), text)
        result.append((exact, near, int(upper), q))
    return result


def run():
    rows = v.load_rows(v.DATA/'inputs.jsonl.gz', 'validation')
    pairs = inputs(rows)
    assert len(rows) == len({r['checkpoint_id'] for r in rows}) == 499
    ROOT.mkdir(exist_ok=True)
    digest = hashlib.sha256(json.dumps(pairs).encode())
    for path in (v.ADAPTER/'adapter_model.safetensors', v.ADAPTER/'adapter_config.json',
                 Path(__file__), Path(v.__file__)):
        digest.update(path.read_bytes())
    manifest = ROOT/'manifest.json'
    if manifest.exists():
        assert json.loads(manifest.read_text()) == digest.hexdigest()
    else:
        v.save(manifest, digest.hexdigest())
    original = v.OUT
    results = {}
    for i, name in enumerate(('exact','near')):
        v.OUT = ROOT/name
        v.OUT.mkdir(exist_ok=True)
        print(name, len(pairs), 'eligible rows. Shared generator prints 499 as denominator.')
        results[name] = {(model, item['id']):item['probability']
                         for model, item in v.generate([p[i] for p in pairs])}
    records = []
    offsets = {r['checkpoint_id']:i for i,r in enumerate(rows)}
    for row, _, end, q in pairs:
        key = row['checkpoint_id']
        for model in ('base','student'):
            def cached(folder):
                i = offsets[key]
                item = json.loads((folder/f'{model}-{i//16*16}.json').read_text())[i%16]
                assert item['id'] == key
                return item['probability']
            old = cached(DEST/('up' if end else 'down'))
            records.append(dict(id=key, family=row['family'], domain=row['domain'],
                model=model, end=end, quote=q, original=cached(original), previous=old,
                exact=results['exact'][model,key], near=results['near'][model,key]))
    v.save(ROOT/'records.json', records)
    print('model endpoint N parsed_exact parsed_near paired mean_abs median_abs jumps_50pp changed_from_785')
    for model in ('base','student'):
        for end in (0,1):
            group = [r for r in records if r['model']==model and r['end']==end]
            diffs = [abs(r['exact']-r['near']) for r in group if None not in (r['exact'],r['near'])]
            print(model,end,len(group),*(sum(r[k] is not None for r in group) for k in ('exact','near')),
                  len(diffs),round(mean(diffs),5) if diffs else None,median(diffs) if diffs else None,
                  sum(d>=.5 for d in diffs),sum(r['previous']!=r['exact'] for r in group))
    print('Brazil student diagnostics: date, original quote, original forecast, previous endpoint, exact, near')
    for r in records:
        if (r['model']=='student' and r['family']=='brazil-elections-2026' and r['end']==1
                and None not in (r['original'],r['previous']) and abs(r['original']-r['previous'])>=.5):
            print(r['id'][-8:], *(r[k] for k in ('quote','original','previous','exact','near')))


if __name__ == '__main__':
    run()
