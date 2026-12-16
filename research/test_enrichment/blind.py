"""Build and fingerprint blind prompts only. No forecasting or scoring."""
import json, subprocess, hashlib, re
from datetime import datetime as dt, timedelta
from pathlib import Path
from collections import Counter

ROOT=Path(__file__).resolve().parent
REV='d701229f44b37130faca9626af015f555af9a3be'
def lines(path):
    return list(map(json.loads,(ROOT/path).read_text().splitlines()))

def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def prepare():
    inv={r['checkpoint_id']:r for r in lines('inventory.jsonl')}
    seen=set((ROOT/'earlier_ids.txt').read_text().splitlines())
    assert len(seen)==239 and seen<=inv.keys()
    overlap={inv[k]['family'] for k in seen}
    prompt=json.loads((ROOT/'template.json').read_text())
    raw={r['checkpoint_id']:r for r in lines('../../training_data/multi_checkpoint_v1/full/checkpoints.jsonl') if r['split']=='test'}
    assert raw.keys()==inv.keys()
    baseline={}
    for name in [f'batch{i}' for i in range(1,10)]+['hard_number_upgrade']:
        data=subprocess.check_output(['git','show',REV+':experiments/test_checkpoint_evidence/'+name+'_evidence.jsonl'],cwd=ROOT)
        for r in map(json.loads,data.splitlines()):
            baseline[r['checkpoint_id']]=r['evidence']
    blocks={}
    for r in lines('supplements.jsonl'):
        k=r['checkpoint_id']
        x=raw[k]
        assert all(inv[k][a]==x[a] for a in ('event_key','as_of_utc','crowd_observed_at_utc'))
        t,q=map(dt.fromisoformat,(x['as_of_utc'],x['crowd_observed_at_utc']))
        def allowed(s):
            p=dt.fromisoformat(s)
            return p<q and p+timedelta(days=1)<=t
        assert hashlib.sha256(json.dumps([a['text'] for a in baseline[k]]).encode()).hexdigest()==inv[k]['baseline_text_hash']
        facts=[(a['text'],a['published_at_utc'],a['source_url']) for a in baseline[k] if a['kind']=='hard_number' and allowed(a['published_at_utc'])]
        for a in r['supplement']:
            assert allowed(a['published_by'])
            if a['unit'] in ('version','flight number'):continue
            facts.append((f"{a['series']}, {a['period']}: {a['value']} {a['unit']}.",a['published_by'],a['url']))
        block='\n'.join(dict.fromkeys(f'- {text} (published by {date}, {url})' for text,date,url in facts))
        blocks[k]=block
        if not r['previous']:continue
        assert r['previous'].rsplit('@',1)[0]==x['event_key']
        quote=str(x['crowd_probability'])
        assert 0<=float(quote)<=1
        head,n=re.subn(r'(?<=the crowd probability is )[0-9.]+\.$',quote+'.',x['input'].strip())
        assert n==1,k
        start=f'Today is {t.date()}. Use only the information below and what was known before today.\n\n'+head+'\n\n'+prompt['middle']+'\n\n'
        end='\n\nThe crowd probability for Yes is '+quote+prompt['end']
        def render(s):
            return [prompt['system'],dict(role='user',content=start+s+end)]
        route='full' if block and blocks[r['previous']]!=block else 'removed'
        yield dict(id=k,family=r['family'],cohort='overlap' if r['family'] in overlap else 'primary',
                   numeric=bool(r['changed_series']),route=route,crowd=x['crowd_probability'],
                   messages=render(block if route=='full' else '[No data supplied.]'))

if __name__=='__main__':
    rows=list(prepare())
    assert len(rows)==len({r['id'] for r in rows})==350
    for cohort in ['primary','overlap']:
        g=[r for r in rows if r['cohort']==cohort]
        print(cohort,len(g),len({r['family'] for r in g}),Counter(r['route'] for r in g),sum(r['numeric'] for r in g))
    result=''.join(json.dumps(dict(id=r['id'],cohort=r['cohort'],route=r['route'],sha256=digest(r)))+'\n' for r in rows)
    path=ROOT/'blind.lock.jsonl'
    if path.exists():
        assert path.read_text()==result,'Input drift'
    else:
        with path.open('x') as f:f.write(result)
    print(digest(rows))
