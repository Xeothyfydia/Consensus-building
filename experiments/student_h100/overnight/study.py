"""E39 and a paired second training seed for E12. Validation only."""
import sys, json, os, re, shutil
from decimal import Decimal as D
from pathlib import Path
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'e12'))
import probability as p
from probability import v, train, fingerprint, sha, lock
from precision import QUOTE
ROOT=v.ROOT/'overnight-2b-v1'
SEEDS={'e39':42,'rationale':137,'probability':137}
SUFFIX='PROBABILITY: <your probability that the question resolves Yes, a decimal between 0 and 1>'
NEW='ADJUSTMENT: <signed decimal change to the crowd Yes probability, including + or - sign. Use +0 to stay, +0.02 to raise by two percentage points or -0.02 to lower by two. The resulting probability must be between 0 and 1.>'

def adjust(msgs):
    s,u=msgs
    assert u['content'].endswith(SUFFIX)
    return [s,dict(u,content=u['content'][:-len(SUFFIX)]+NEW)]

def decode(text,cutoff,c):
    m=re.fullmatch(r'ADJUSTMENT:[ \t]*([+-](?:\d+(?:\.\d+)?|\.\d+))',text.strip())
    if not m or cutoff: return None
    val=D(str(c))+D(m[1])
    return float(val) if 0<=val<=1 else None

def data(arm):
    examples,rows,report=p.inputs()
    assert fingerprint(examples)=='abccb3bfb6213fb9ad4f882fdc8a66271c8a9c56bfa26e8c05989e127cbe26d9'
    assert fingerprint(rows)=='391add2e763f4e7e28ef19b4a5f047bf6ba56bb0117de460338b28abe7ded49e'
    if arm=='rationale':
        examples,_,_=p.build()
        rows=[p.exact(r) for r in v.load_rows(v.DATA/'inputs.jsonl.gz','validation')]
        assert fingerprint(examples)==report['control_sha256'] and fingerprint(rows)==report['validation_sha256']
    elif arm=='e39':
        updated=[]
        for msgs,target in examples:
            c,c2=[D(x) for _,x in QUOTE.findall(msgs[1]['content'])]
            assert c==c2
            value=D(target.split(':')[1].strip())
            delta=value-c
            answer='ADJUSTMENT: '+(format(delta.normalize(),'+f') if delta else '+0')
            assert decode(answer,False,c)==float(value)
            updated.append((adjust(msgs),answer))
        examples=updated
        rows=[dict(r,messages=adjust(r['messages'])) for r in rows]
    return examples,rows,report

def compare(rows,old,new,ref,arm):
    result=p.paired.score(rows,old,new)
    for group in result.values():
        group[arm+'_parsed']=group.pop('e19b_parsed')
        for key in ['complete_only','crowd_fallback']:
            if key not in group: continue
            for mode in ['checkpoint','family']:
                block=group[key][mode]
                b=block['brier']
                b[arm]=b.pop('e19b')
                b[ref]=b.pop('precision_control')
                g=block['gain95']
                g[ref]=g.pop('precision_control')
    return result

def match():
    paths=[ROOT/a/'predictions.json' for a in ('rationale','probability')]
    if all(x.is_file() for x in paths):
        rows=p.inputs()[1]
        v.save(ROOT/'paired-seed137.json',compare(rows,*(json.loads(x.read_text()) for x in paths),'rationale','probability'))

def run(arm,phase):
    if not __debug__: raise RuntimeError('Assertions required')
    seed=SEEDS[arm]
    examples,rows,report=data(arm)
    baseline=p.baseline(rows,report)
    ref='rationale42'
    if arm=='e39':
        baseline=json.loads((p.ROOT/'predictions.json').read_text())
        assert set(baseline)=={r['checkpoint_id'] for r in rows}
        assert all(type(x) in (int,float) and 0<=x<=1 for x in baseline.values())
        check=p.paired.score(rows,baseline,baseline)['all']['complete_only']
        for mode,expected in [('checkpoint',0.16185982853707415),('family',0.12484158430168053)]:
            assert abs(check[mode]['brier']['e19b']-expected)<1e-12
        ref='probability42'
    root=ROOT/arm
    root.mkdir(parents=True,exist_ok=True)
    scratch=Path(os.environ['FORECAST_SCRATCH'])/'overnight-2b-v1'
    out=scratch/arm
    meta=dict(seed=seed,arm=arm,revision=v.REV,training=fingerprint(examples),validation=fingerprint(rows),
              baseline=fingerprint(baseline),code=[sha(Path(f).read_bytes()) for f in
              (__file__,p.__file__,train.__file__,v.__file__,p.paired.__file__)])
    lock(root/'manifest.json',meta)
    if phase=='preflight':
        from huggingface_hub import snapshot_download
        snap=Path(snapshot_download(v.MODEL,revision=v.REV,local_files_only=True))
        assert (snap/'config.json').is_file() and any(snap.glob('*.safetensors'))
        for f in snap.glob('*.safetensors.index.json'):
            assert all((snap/x).is_file() for x in set(json.loads(f.read_text())['weight_map'].values()))
        print(arm,seed,len(examples),len(rows),'verified')
        return
    if phase=='train':
        train.prepare=lambda *args:examples
        train.run(SimpleNamespace(teacher=arm,forecasts=None,output=scratch,seed=seed))
        assert (out/'complete').read_text().strip()=='387 steps'
        assert (out/'dataset.sha256').read_text().strip()==meta['training']
        dst=root/'adapter'
        dst.mkdir(exist_ok=True)
        for f in (out/'adapter').iterdir():
            if f.is_file():
                target=dst/f.name
                if not target.exists():
                    tmp=dst/(f.name+'.tmp')
                    shutil.copy2(f,tmp)
                    tmp.replace(target)
                assert sha(target.read_bytes())==sha(f.read_bytes())
        lock(root/'trained.json',dict(adapter=sha((dst/'adapter_model.safetensors').read_bytes())))
        return
    assert phase=='evaluate'
    v.ADAPTER=root/'adapter'
    v.OUT=root/'validation'
    v.OUT.mkdir(exist_ok=True)
    adapter=sha((v.ADAPTER/'adapter_model.safetensors').read_bytes())
    assert json.loads((root/'trained.json').read_text())==dict(adapter=adapter)
    lock(v.OUT/'manifest.json',dict(adapter=adapter,**meta))
    records=[x for model,x in v.generate(rows) if model=='student']
    pred={}
    for r,x in zip(rows,records,strict=True):
        assert r['checkpoint_id']==x['id']
        pred[x['id']]=decode(x['answer'],x['cutoff'],r['crowd_probability']) if arm=='e39' else x['probability']
    assert len(pred)==499
    v.save(root/'predictions.json',pred)
    scores=compare(rows,baseline,pred,ref,arm)
    scores['cutoffs']=sum(x['cutoff'] for x in records)
    v.save(root/'scores.json',scores)
    print(json.dumps(scores['all'],indent=2))
    match()
if __name__=='__main__': run(*sys.argv[1:])
