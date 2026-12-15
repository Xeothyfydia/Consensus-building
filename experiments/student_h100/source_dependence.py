"""Independent-source prompt intervention. Run from experiments/student_h100."""
import argparse
import json
from collections import defaultdict
from pathlib import Path
from subprocess import check_output
import numpy as np
from e19b.precision import exact
from run_codex_pairs import RULE, sha, generate
from validate import DATA, HERE, load_rows

NOTE = """Count independent observations, not mentions. Treat a repeated report of one underlying measurement, a calculation from it, and commentary quoting it as one signal. Where dependence is unclear, do not assume corroboration. Size any departure using only the distinct evidence that remains. Do not infer extra confidence from repetition."""
ARMS = ('control','dependence')


def packets():
    families = defaultdict(list)
    rows = load_rows(DATA/'inputs.jsonl.gz','validation')
    assert len(rows)==499
    for r in rows:
        families[r['family']].append(r)
    assert len(families)==33
    for family,group in sorted(families.items()):
        r = min(group,key=lambda x:sha('dependence-v1/'+x['checkpoint_id']))
        prompt = '\n\n'.join(m['content'] for m in exact(r)['messages'])
        end = 'End your reply with exactly this format and nothing after it:'
        assert prompt.count(end)==1
        yield r,dict(control=prompt,dependence=prompt.replace(end,NOTE+'\n\n'+end))


def report(items, records):
    assert len(records)==66
    if 'worker' in records[0]:
        assert len(set(x['worker'] for x in records))==12
    else:
        assert len(set(x['session_hash'] for x in records))==66
    labels=json.loads((HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    losses=[]
    for r,_ in items:
        p=[x['probability'] for x in records if x['id']==r['checkpoint_id']]
        assert len(p)==2
        losses.append((np.array(p+[r['crowd_probability']])-labels[r['event_key']])**2)
    losses=np.array(losses)
    draws=np.random.default_rng(42).integers(0,len(items),(10000,len(items)))
    print('Brier control, intervention, crowd:',losses.mean(axis=0))
    for i in (0,2):
        g=losses[:,i]-losses[:,1]
        print('Gain against',('control','','crowd')[i],g.mean(),'95%',np.quantile(g[draws].mean(axis=1),[.025,.975]),
              'minimum leave-one-out gain',(g.sum()-max(g))/(len(items)-1))


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--model')
    ap.add_argument('--out',type=Path)
    args=ap.parse_args()
    items=list(packets())
    digest=sha(json.dumps([(r['checkpoint_id'],p) for r,p in items],sort_keys=True))
    print('33 pairs',digest,flush=True)
    if not args.model:
        return
    assert digest=='1319eecc3d2b155fbd02353f741451159bcc1534901d40535d911ef203f065cf'
    version=check_output(['codex','--version'],text=True).strip()
    args.out.mkdir(exist_ok=True,parents=True)
    records=[]
    for r,p in items:
        pair={}
        for arm in sorted(ARMS,key=lambda a:sha(a+r['checkpoint_id'])):
            path=args.out/(sha(p[arm])+'.json')
            meta=dict(id=r['checkpoint_id'],arm=arm,model=args.model,version=version,
                      prompt_sha256=sha(p[arm]),rule=sha(RULE),effort='medium')
            if not path.exists():
                thread,rationale,probability=generate(p[arm],args.model)
                with path.open('x',encoding='utf8') as f:
                    json.dump(dict(**meta,session_hash=thread,rationale=rationale,probability=probability),f)
            row=json.loads(path.read_text())
            assert all(row[k]==v for k,v in meta.items()) and 0<=row['probability']<=1 and row['rationale'].strip()
            pair[arm]=row
        records.extend(pair[a] for a in ARMS)
    frozen=args.out/'frozen.json'
    data=json.dumps(records,sort_keys=True)
    if not frozen.exists():
        with frozen.open('x') as f:
            f.write(data)
    assert frozen.read_text()==data
    print('Frozen SHA256',sha(data),flush=True)
    report(items,records)


if __name__=='__main__':
    main()
