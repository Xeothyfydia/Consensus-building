"""E40. Use --check for CPU packet checks, --preflight for VM checks, --run under Slurm."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import validate as v

OUT = v.ROOT / 'e40-2b-v1'
HASHES = {
    'adapter_config.json': '1627e06c2ababd103d34c987601834257ba0a411c60866c6fc46d12c00633849',
    'adapter_model.safetensors': '716caddb996332ce4c27a64610c808df150b0638c6495818fd5ce2f89021c1c8',
}
SYSTEM = "You are a careful forecaster. Estimate the probability that the specified event resolves Yes using only the supplied information."
END = """Check the resolution criteria, deadline and relevant evidence. Estimate the probability of Yes.

End your reply with exactly this format and nothing after it:
RATIONALE: <at most 80 words explaining the key evidence and uncertainties>
PROBABILITY: <your probability that the question resolves Yes, a decimal between 0 and 1>"""
FIELD = "Crowd probability for Yes: "
ARMS = ['base_hidden','base_visible','student_hidden','student_visible']
INDIRECT = re.compile(r"market.implied|implied prob|traders. odds|OIS cumulative|Tokyo Tanshi", re.I)


def packet(r):
    system, user = r['messages']
    assert system['role']=='system' and user['role']=='user'
    text = user['content']
    pre, quote, rest = re.split(r'\nAs of \d{4}-\d\d-\d\d, the crowd probability is (\d\.\d{3})\.\n', text)
    evidence, repeat, _ = re.split(r'The crowd probability for Yes is (\d\.\d{3})\.', rest)
    assert quote == repeat and abs(float(quote)-r['crowd_probability']) <= .000501
    if 'HARD NUMBERS' in evidence:
        intro, facts = evidence.strip().split('\n\n',1)
        assert intro.startswith('HARD NUMBERS') and facts.strip()
        evidence = 'HARD NUMBERS\n'+facts
    else:
        assert not evidence.strip()
    body = (pre.rstrip()+'\n\n'+evidence.strip()).strip()
    assert not re.search(r'crowd|price of (yes|no)|market probability|prediction market odds',body,re.I)
    assert body.count('HARD NUMBERS') == int(r['evidence_class']=='hard_numbers')
    def make(value):
        return dict(checkpoint_id=r['checkpoint_id'], messages=[
            dict(role='system',content=SYSTEM),
            dict(role='user',content=body+'\n\n'+FIELD+value+'\n\n'+END)])
    hidden, visible = make('unavailable'), make(quote)
    assert visible['messages'][1]['content'].replace(FIELD+quote,FIELD+'unavailable') == hidden['messages'][1]['content']
    return hidden, visible, bool(INDIRECT.search(body))


def prepare():
    rows = v.load_rows(v.DATA/'inputs.jsonl.gz','validation')
    assert len(rows)==len({r['checkpoint_id'] for r in rows})==499
    assert len({r['family'] for r in rows})==33
    hidden, visible, flags = zip(*(packet(r) for r in rows))
    variants = {'hidden':hidden,'visible':visible}
    digest = hashlib.sha256(json.dumps(variants,sort_keys=True).encode()).hexdigest()
    print('499 prompt pairs verified. Indirect market signals:',sum(flags),'SHA256:',digest)
    return rows,variants,flags,digest


def score(rows, flags, results):
    labels = json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    ids = [r['checkpoint_id'] for r in rows]
    assert all(set(results[a])==set(ids) for a in ARMS)
    ps = np.array([[results[a][i] for a in ARMS] for i in ids],float)
    assert np.all(np.isnan(ps) | ((ps>=0)&(ps<=1)))
    y = np.array([labels[r['event_key']] for r in rows])
    assert set(y)=={0,1}
    loss = (np.column_stack([ps,[r['crowd_probability'] for r in rows]])-y[:,None])**2
    # Positive favors exposing the quote, or the visible model over crowd.
    contrasts = dict(base=[1,-1,0,0,0],student=[0,0,1,-1,0],
                     student_minus_base=[-1,1,1,-1,0],
                     base_vs_crowd=[0,-1,0,0,1],student_vs_crowd=[0,0,0,-1,1])
    C = np.array(list(contrasts.values())).T
    summary = {}
    for group in ('overall','political','nonpolitical','exclude_indirect'):
        mask = np.array([group in ('overall',r['domain']) or (group=='exclude_indirect' and not f)
                         for r,f in zip(rows,flags)])
        z = loss[mask]
        fam = np.array([r['family'] for r in rows])[mask]
        valid = np.isfinite(z).all(axis=1)
        item = summary[group] = dict(n=len(z),paired=int(valid.sum()),
            parsed=dict(zip(ARMS,np.isfinite(z[:,:4]).sum(axis=0).tolist())))
        for mode in ('checkpoint','family'):
            def aggregate(x, families):
                names, inv, sizes = np.unique(families,return_inverse=True,return_counts=True)
                sums = np.zeros((len(names),5))
                np.add.at(sums,inv,x)
                if mode=='family':
                    return sums/sizes[:,None], np.ones(len(names))
                return sums,sizes
            bounds=[]
            for fill in (0,1):
                sums,w = aggregate(np.nan_to_num(z,nan=fill),fam)
                bounds.append(sums.sum(axis=0)/w.sum())
            lo,hi=bounds
            lower = lo@C.clip(min=0)+hi@C.clip(max=0)
            upper = hi@C.clip(min=0)+lo@C.clip(max=0)
            table=item[mode]=dict(full_gain_bounds=dict(zip(contrasts,np.stack([lower,upper],axis=1).tolist())))
            if not valid.any():
                continue
            sums,w = aggregate(z[valid],fam[valid])
            b = sums.sum(axis=0)/w.sum()
            draws = np.random.default_rng(42).integers(len(w),size=(10000,len(w)))
            boot = sums[draws].sum(axis=1)/w[draws].sum(axis=1)[:,None]
            ci = np.quantile(boot@C,[.025,.975],axis=0)
            table.update(families=len(w),brier=dict(zip(ARMS+['crowd'],b.tolist())),
                         gain95=dict(zip(contrasts,np.vstack([b@C,ci]).T.tolist())))
    return summary


def main():
    parser = argparse.ArgumentParser()
    options = parser.add_mutually_exclusive_group(required=True)
    for key in ['check','preflight','run']:
        options.add_argument('--'+key,action='store_true')
    args = parser.parse_args()
    rows,variants,flags,digest = prepare()
    if args.check:
        return
    from huggingface_hub import snapshot_download
    snapshot = Path(snapshot_download(v.MODEL,revision=v.REV,local_files_only=True))
    assert (snapshot/'config.json').is_file() and any(snapshot.glob('*.safetensors'))
    for file,h in HASHES.items():
        assert hashlib.sha256((v.ADAPTER/file).read_bytes()).hexdigest()==h, file
    print('Pinned base snapshot found and adapter hashes verified')
    if args.preflight:
        return
    OUT.mkdir(parents=True,exist_ok=True)
    manifest = dict(prompt_hash=digest,model=v.MODEL,revision=v.REV,adapter=HASHES,
                    indirect=[r['checkpoint_id'] for r,f in zip(rows,flags) if f],
                    code={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in [Path(__file__),Path(v.__file__),v.HERE/'train.py']})
    path = OUT/'manifest.json'
    if path.exists():
        assert json.loads(path.read_text())==manifest
    else:
        assert not any((OUT/k).exists() for k in variants)
        v.save(path,manifest)
    results = {a:{} for a in ARMS}
    for condition,inputs in variants.items():
        print('Starting',condition)
        v.OUT = OUT/condition
        v.OUT.mkdir(exist_ok=True)
        for arm,item in v.generate(inputs):
            results[arm+'_'+condition][item['id']] = item['probability']
    report = score(rows,flags,results)
    v.save(OUT/'scores.json',report)
    print(json.dumps(report['overall'],indent=2))
    print('Saved',OUT/'scores.json')


if __name__=='__main__':
    main()
