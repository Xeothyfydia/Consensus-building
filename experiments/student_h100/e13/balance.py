"""Matched E13 family sampling study using the saved E19B precision control."""
from collections import defaultdict, Counter
from pathlib import Path
import json, random, sys, os
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'e12'))
import probability as prior
from probability import baseline, lock, train, paired, v, sha, fingerprint, SimpleNamespace, shutil
from dataset import cohort
ARMS = ('equal','sqrt')

def sample(kept, arm):
    assert arm in ARMS
    rng=random.Random(42)
    buckets=defaultdict(list)
    for i,r in enumerate(kept):
        buckets[r['family']].append(i)
    # Largest remainder apportionment with seeded tie-breaking.
    weights={f: (1 if arm=='equal' else len(ids)**.5) for f,ids in buckets.items()}
    quotas={f: len(kept)*w/sum(weights.values()) for f,w in weights.items()}
    counts={f:int(q) for f,q in quotas.items()}
    order=sorted(buckets,key=lambda f:(counts[f]-quotas[f],rng.random()))
    for f in order[:len(kept)-sum(counts.values())]:
        counts[f]+=1
    indices=[]
    for f,ids in buckets.items():
        left=counts[f]
        while left:
            take=min(left,len(ids))
            indices.extend(rng.sample(ids,take))
            left-=take
    rng.shuffle(indices)
    assert len(indices)==len(kept)==2061
    assert Counter(kept[i]['family'] for i in indices)==counts
    assert all(abs(counts[f]-quotas[f])<1 for f in counts)
    return indices,counts

def inputs(arm):
    control,_,report=paired.build()
    assert report==json.loads((paired.HERE/'verified.json').read_text())
    kept,_=cohort()
    rows=[paired.exact(r) for r in v.load_rows(v.DATA/'inputs.jsonl.gz','validation')]
    assert fingerprint(rows)==report['validation_sha256']
    assert not {r['family'] for r in kept} & {r['family'] for r in rows}
    indices,counts=sample(kept,arm)
    print(arm,len(counts),'families,',len(set(indices)),'distinct checkpoints, max repeats',max(Counter(indices).values()))
    return [control[i] for i in indices],rows,report,dict(counts=counts,ids=[kept[i]['checkpoint_id'] for i in indices])

def score(rows,old,new):
    result=paired.score(rows,old,new)
    for g in result.values():
        g['balanced_parsed']=g.pop('e19b_parsed')
        for policy in ('crowd_fallback','complete_only'):
            for mode in ('checkpoint','family'):
                if policy in g:
                    b=g[policy][mode]['brier']
                    b['balanced']=b.pop('e19b')
    return result

def main(mode):
    if not __debug__:
        raise RuntimeError('Do not disable assertions')
    arm=sys.argv[2]
    ROOT=v.ROOT/'e13-2b-v1'/arm
    examples, rows, report, plan = inputs(arm)
    old = baseline(rows,report)
    scratch = Path(os.environ['FORECAST_SCRATCH'])/'students-e13-v1'
    out = scratch/arm
    ROOT.mkdir(parents=True,exist_ok=True)
    manifest = dict(training=fingerprint(examples),validation=fingerprint(rows),
                    control=fingerprint(old),revision=v.REV,examples=len(examples),
                    code=[sha(Path(p).read_bytes()) for p in
                          (__file__,prior.__file__,train.__file__,v.__file__,paired.__file__)])
    lock(ROOT/'sample.json',plan)
    lock(ROOT/'manifest.json',manifest)
    if mode=='preflight':
        from huggingface_hub import snapshot_download
        snap = Path(snapshot_download(v.MODEL,revision=v.REV,local_files_only=True))
        assert (snap/'config.json').is_file() and any(snap.glob('*.safetensors'))
        for f in snap.glob('*.safetensors.index.json'):
            assert all((snap/x).is_file() for x in set(json.loads(f.read_text())['weight_map'].values()))
        print('E13 verified 2061 sampled rationale pairs, 499 validation inputs and saved E19B control.')
    elif mode=='train':
        train.prepare = lambda teacher,directory: examples
        train.run(SimpleNamespace(teacher=arm,forecasts=None,output=scratch))
        assert (out/'dataset.sha256').read_text().strip()==manifest['training']
        assert (out/'complete').read_text().strip()=='387 steps'
        folder = ROOT/'adapter'
        folder.mkdir(exist_ok=True)
        for src in (out/'adapter').iterdir():
            if not src.is_file():
                continue
            dst = folder/src.name
            if not dst.exists():
                tmp = dst.with_suffix(dst.suffix+'.tmp')
                shutil.copy2(src,tmp)
                tmp.replace(dst)
            assert sha(dst.read_bytes())==sha(src.read_bytes())
        lock(ROOT/'trained.json',dict(steps=387,adapter=sha((folder/'adapter_model.safetensors').read_bytes())))
    elif mode=='evaluate':
        v.ADAPTER = ROOT/'adapter'
        v.OUT = ROOT/'validation'
        v.OUT.mkdir(exist_ok=True)
        digest = sha((v.ADAPTER/'adapter_model.safetensors').read_bytes())
        assert json.loads((ROOT/'trained.json').read_text())==dict(steps=387,adapter=digest)
        lock(v.OUT/'manifest.json',dict(adapter=digest,**manifest))
        records = [r for arm,r in v.generate(rows) if arm=='student']
        assert len(records)==499
        new = {r['id']:r['probability'] for r in records}
        result = score(rows,old,new)
        result['output_checks'] = dict(cutoffs=sum(r['cutoff'] for r in records),
            rationale_lines=sum('RATIONALE:' in r['answer'] for r in records))
        v.save(ROOT/'predictions.json',new)
        v.save(ROOT/'scores.json',result)
        print(json.dumps(result['all'],indent=2),result['output_checks'])
    else:
        raise ValueError(mode)


if __name__=='__main__':
    main(sys.argv[1])
