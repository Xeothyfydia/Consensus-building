"""Matched exploratory validation, one randomly hashed case per family."""
from source_dependence import packets,sha,HERE
from datetime import date
from pathlib import Path
import re,json,sys
import numpy as np
base=Path('/tmp/age-v1')
frozen=HERE/'age_answers.jsonl'
arms=['control','metric','age']
def trials():
    for j,(r,p) in enumerate(packets()):
        original=p['control']
        dates=re.findall(r'published (\d{4}-\d\d-\d\d)',original)
        ages=[(date.fromisoformat(r['as_of_utc'][:10])-date.fromisoformat(d)).days for d in dates]
        assert ages and min(ages)>=0
        notes=['','Identify the exact Yes event and its complement. Distinguish observed quantities such as vote shares, rates and benchmark scores from the probability of Yes. Consider the strongest contrary fact. Check that your final probability is for Yes and agrees with your reasoning.',
          'Publication ages in UTC calendar days, in order of the explicitly published items: '+', '.join(map(str,ages))+'. These are publication dates, not measurement periods. Identify what is fresh enough to change the forecast, allow for news already priced, and distinguish historical context from a current measurement.']
        end='End your reply with exactly this format and nothing after it:'
        for k,note in enumerate(notes):
            prompt=original.replace(end,note+'\n\n'+end) if note else original
            yield dict(batch=str(j%3)+ 'abc'[(k+j%3)%3],id=r['checkpoint_id'],arm=arms[k],prompt_sha256=sha(prompt)),prompt
def collect():
    out=[]
    for b in sorted(set(m['batch'] for m,p in trials())):
        rows=[(m,p) for m,p in trials() if m['batch']==b]
        folder=base/b
        folder.mkdir(exist_ok=True,parents=True)
        data=json.dumps([p for m,p in rows],ensure_ascii=False)
        path=folder/'packet.json'
        if path.exists(): assert path.read_text()==data
        else: path.write_text(data)
        if 'freeze' in sys.argv:
            for (m,p),a in zip(rows,json.loads((folder/'out.json').read_text()),strict=True):
                match=re.fullmatch(r'RATIONALE: (.+?)\s+PROBABILITY: (\d*\.?\d+)',a.strip(),re.S)
                assert match and len(match[1].split())<=80 and 0<=float(match[2])<=1,(b,m)
                out.append(dict(m,answer=a,probability=float(match[2])))
    if out:
        assert len(out)==99
        with frozen.open('x') as f:
            for r in out: print(json.dumps(r),file=f)
def score():
    rows=[json.loads(x) for x in frozen.read_text().splitlines()]
    index={(r['id'],r['arm']):r for r in rows}
    assert len(index)==len(rows)==99
    for m,p in trials():
        r=index[m['id'],m['arm']]
        assert m.items()<=r.items() and float(r['answer'].split('PROBABILITY:')[-1])==r['probability']
    labels=json.loads((HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    loss=np.array([[(v-labels[r['event_key']])**2 for v in [index[r['checkpoint_id'],a]['probability'] for a in arms]+[r['crowd_probability']]] for r,_ in packets()])
    print(arms+['crowd'],loss.mean(axis=0))
    ix=np.random.default_rng(42).integers(0,33,(10000,33))
    for i in [1,2]:
        for j in [0,3]:
            g=loss[:,j]-loss[:,i]
            print(arms[i],'vs',(arms+['crowd'])[j],g.mean(),np.quantile(g[ix].mean(1),[.025,.975]),'min LOFO',(g.sum()-max(g))/32)
if __name__=='__main__':
    if sys.argv[1:]==['score']: score()
    else: collect()
