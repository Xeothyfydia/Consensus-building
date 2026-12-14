"""Usage: python compare.py processed_forecast_sets.tar.gz"""
from collections import defaultdict
from datetime import date
from pathlib import Path
import gzip, hashlib, json, sys, tarfile
import numpy as np

here = Path(__file__).resolve().parent
archive = Path(sys.argv[1])
assert hashlib.sha256(archive.read_bytes()).hexdigest() == '2b1a5137bcd2e37293c999dd8a5af29d86c33ac055c79c5b7f7994e3504e6519'
models = ['gpt-5.5-2026-04-23','claude-opus-4-7-1024','gemini-3.1-pro-preview-high']
names = {m+'-zero-shot-with-freeze-values':m for m in models}
rows = [r for r in map(json.loads,gzip.open(here.parent/'teacher_cpu_preflight/inputs.jsonl.gz')) if r['split']=='validation']
labels = json.loads((here.parent/'student_h100/validation_labels_DO_NOT_PROMPT.json').read_text())
days = defaultdict(lambda:defaultdict(dict))
ids = {r['event_key'].lower() for r in rows}
with tarfile.open(archive,'r|gz') as tar:
    for file in tar:
        if not file.isfile() or not file.name.endswith('.json'):
            continue
        if not any(m in file.name for m in ('gpt-5.5','claude-opus-4-7','gemini-3.1-pro')):
            continue
        obj = json.load(tar.extractfile(file))
        model = names.get(obj.get('model'))
        if not model:
            continue
        day = obj['forecast_due_date']
        for item in obj['forecasts']:
            key = (item['source']+':'+str(item['id'])).lower()
            if key not in ids or item.get('imputed') or item['forecast'] is None:
                continue
            assert item['forecast_due_date'][:10]==day
            assert model not in days[key][day]
            days[key][day][model] = (item['forecast'],item['market_value_on_due_date'],item['resolved_to'])

paired = []
for r in rows:
    key = r['event_key']
    for day, group in sorted(days[key.lower()].items(),reverse=True):
        lag = (date.fromisoformat(r['as_of_utc'][:10])-date.fromisoformat(day)).days
        if not 1<=lag<=14 or len(group)!=len(names):
            continue
        market, = {x[1] for x in group.values()}
        if market is None:
            continue
        assert all(x[2] in (None, labels[key]) for x in group.values())
        p = {m:group[m][0] for m in models}
        p['mean'] = sum(p.values())/len(p)
        p['same_round_market'] = market
        p['checkpoint_crowd'] = r['crowd_probability']
        assert all(0<=v<=1 for v in p.values())
        paired.append(dict(id=r['checkpoint_id'],event=key, family=r['family'],day=day,lag=lag,p=p,y=labels[key]))
        break

def summarize(sample):
    families, idx = np.unique([r['family'] for r in sample],return_inverse=True)
    n = len(families)
    w = np.bincount(idx)
    draws = np.random.default_rng(42).multinomial(n,np.full(n,1/n),size=10000)
    losses = {k:np.bincount(idx,weights=[(r['p'][k]-r['y'])**2 for r in sample]) for k in paired[0]['p']}
    result = dict(rows=len(sample),events=len({r['event'] for r in sample}),families=n)
    for mode, weights in [('checkpoint',w),('family',np.ones(n))]:
        block = result[mode] = {}
        for m, totals in losses.items():
            score = totals / w * weights
            delta = (losses['same_round_market']-totals)/w*weights
            block[m] = dict(brier=score.sum()/weights.sum(),gain=delta.sum()/weights.sum(),
                interval=np.quantile((draws@delta)/(draws@weights),[.025,.975]).tolist())
    return result

report = dict(checkpoints=summarize(paired),unique_rounds=summarize(list({(r['event'],r['day']):r for r in paired}.values())))
for name,data in [('matches',paired),('report',report)]:
    (here/(name+'.json')).write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
print(report['checkpoints'])
