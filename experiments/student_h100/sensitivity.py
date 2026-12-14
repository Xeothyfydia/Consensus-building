"""Validation-only paired evidence removal and +/-5 percentage point quote sensitivity."""
import copy
import re
import hashlib
import numpy as np
import validate as v
from diagnose import collect

DEST = v.ROOT/'sensitivity-2b-v1'


def variant(rows, arm):
    batch = copy.deepcopy(rows)
    for row in batch:
        msg = row['messages'][1]
        text = msg['content']
        if arm == 'remove':
            before, block = text.split('HARD NUMBERS\n')
            data, after = block.split('\n\nThe crowd probability for Yes is ')
            guide, facts = data.split('\n\n', 1)
            assert facts.strip() and guide.strip()
            msg['content'] = before+'HARD NUMBERS\n'+guide+'\n\n[No data supplied.]\n\nThe crowd probability for Yes is '+after
        else:
            def shift(m):
                p = float(m[2])
                assert abs(p-row['crowd_probability']) < .000501
                return m[1]+format(min(1.,max(0.,p+(.05 if arm=='up' else -.05))),'.3f')
            msg['content'], n = re.subn(r'(the crowd probability is |The crowd probability for Yes is )(0\.\d+)',shift,text)
            assert n == 2
    return batch


def cohorts(rows):
    hard = [r for r in rows if r['evidence_class']=='hard_numbers']
    assert len(hard)==462
    return {'remove':hard,'up':rows,'down':rows}


def run():
    rows = v.load_rows(v.DATA/'inputs.jsonl.gz','validation')
    original = {r['id']:r for r in collect(rows)}
    by_id = {r['checkpoint_id']:r['messages'][1]['content'] for r in rows}
    DEST.mkdir(exist_ok=True)
    forecasts = {}
    for arm, group in cohorts(rows).items():
        inputs = variant(group,arm)
        v.OUT = DEST/arm
        v.OUT.mkdir(exist_ok=True)
        manifest = v.OUT/'manifest.json'
        digest = hashlib.sha256(v.json.dumps(inputs).encode())
        for path in (v.ADAPTER/'adapter_model.safetensors',v.ADAPTER/'adapter_config.json',
                     v.Path(__file__),v.Path(v.__file__)):
            digest.update(path.read_bytes())
        if manifest.exists():
            assert v.json.loads(manifest.read_text()) == digest.hexdigest()
        else:
            v.save(manifest,digest.hexdigest())
        forecasts[arm] = {name:{} for name in ('student','base')}
        for name,item in v.generate(inputs):
            forecasts[arm][name][item['id']] = item['probability']
    result = {}
    for name in ('base','student'):
        report = result[name] = {}
        for arm in forecasts:
            report[arm+'_parsed'] = sum(p is not None for p in forecasts[arm][name].values())
        for mode in ('gain_from_numbers','quote_response'):
            values, families = [], []
            for key,r in original.items():
                if mode == 'gain_from_numbers':
                    if key not in forecasts['remove'][name]:
                        continue
                    a,b = forecasts['remove'][name][key], r[name]
                    a,b = [r['crowd'] if p is None else p for p in (a,b)]
                    values.append((a-r['y'])**2-(b-r['y'])**2)
                else:
                    a,b = [forecasts[arm][name][key] for arm in ('up','down')]
                    if a is None or b is None:
                        continue
                    p = float(re.search(r'The crowd probability for Yes is (0\.\d+)',by_id[key])[1])
                    values.append((a-b)/(min(1.,p+.05)-max(0.,p-.05)))
                families.append(r['family'])
            unique, idx = np.unique(families,return_inverse=True)
            counts = np.bincount(idx)
            sums = np.bincount(idx,weights=values)
            n = len(unique)
            draws = np.random.default_rng(42).multinomial(n,np.full(n,1/n),size=10000)
            stats = report[mode] = dict(pairs=len(values),families=n)
            for unit,x,w in [('checkpoint',sums,counts),('family',sums/counts,np.ones(n))]:
                stats[unit] = [sum(x)/sum(w),*np.quantile((draws@x)/(draws@w),[.025,.975])]
    v.save(DEST/'summary.json',result)
    print(v.json.dumps(result,indent=2))


if __name__ == '__main__':
    run()
