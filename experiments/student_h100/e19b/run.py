"""Matched E19B run on one allocated GPU, with separate persistent results."""
from dataset import HERE, build, fingerprint, json, sha, train, Path
from types import SimpleNamespace
from precision import exact
import os
import sys
import shutil
import validate as v
import numpy as np

ROOT = v.ROOT/'e19b-2b-v1'
ARMS = ('control','e19b')

def check():
    control, examples, report = build()
    if report!=json.loads((HERE/'verified.json').read_text()):
        raise ValueError('E19B inputs have changed')
    original=train.prepare('codex',v.ROOT/'27b-full-v1')
    assert fingerprint(original)==report['baseline_sha256']
    assert sum(a!=b for a,b in zip(control,examples,strict=True))==172
    assert all(a[0]==b[0] for a,b in zip(control,examples,strict=True))
    return dict(control=control,e19b=examples), report

def score(rows,baseline,generated):
    labels=json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    assert set(baseline)==set(generated)=={r['checkpoint_id'] for r in rows}
    report={}
    for domain in ['all','political','nonpolitical','without_brazil']:
        group=[r for r in rows if domain in ('all',r['domain']) or
               (domain=='without_brazil' and r['family']!='brazil-elections-2026')]
        keys=[r['checkpoint_id'] for r in group]
        y=np.array([labels[r['event_key']] for r in group])
        q=np.array([r['crowd_probability'] for r in group])
        old=np.array([baseline[k] for k in keys],float)
        new=np.array([generated[k] for k in keys],float)
        good=np.isfinite(new)&np.isfinite(old)
        assert np.all((new[good]>=0)&(new[good]<=1))
        rec=report[domain]=dict(n=len(group),parsed=int(good.sum()),control_parsed=int(np.isfinite(old).sum()),e19b_parsed=int(np.isfinite(new).sum()))
        for policy,keep in [('crowd_fallback',np.ones(len(group),bool)),('complete_only',good)]:
            if not keep.any(): continue
            losses=(np.column_stack([q,np.where(np.isfinite(old),old,q),np.where(np.isfinite(new),new,q)])-y[:,None])**2
            fam=np.array([r['family'] for r in group])[keep]
            names,ix,n=np.unique(fam,return_inverse=True,return_counts=True)
            sums=np.zeros((len(names),3))
            np.add.at(sums,ix,losses[keep])
            count=len(n)
            w=np.random.default_rng(42).multinomial(count,np.full(count,1/count),10000)
            block=rec[policy]=dict(families=count)
            for mode,x,den in [('checkpoint',sums,n),('family',sums/n[:,None],np.ones(count))]:
                b=x.sum(axis=0)/den.sum()
                boot=(w@x)/(w@den)[:,None]
                names=['crowd','precision_control','e19b']
                ci={m:[b[i]-b[2],*np.quantile(boot[:,i]-boot[:,2],[.025,.975])] for i,m in enumerate(names[:2])}
                block[mode]=dict(brier=dict(zip(names,b.tolist())),gain95=ci)
    return report

def main(mode,arm):
    assert arm in ARMS
    examples,report=check()
    rows=[exact(r) for r in v.load_rows(v.DATA/'inputs.jsonl.gz','validation')]
    assert fingerprint(rows)==report['validation_sha256']
    work=Path(os.environ['FORECAST_SCRATCH'])/'students-e19b-precision-v1'
    out=work/arm
    root=ROOT/arm
    if mode=='preflight':
        from huggingface_hub import snapshot_download
        snap=Path(snapshot_download(v.MODEL,revision=v.REV,local_files_only=True))
        assert (snap/'config.json').is_file() and any(snap.glob('*.safetensors'))
        print('Verified matched full-precision datasets',report)
    elif mode=='train':
        # Use the unmodified original trainer in this process with just the selected examples.
        train.prepare=lambda teacher,directory:examples[arm]
        train.run(SimpleNamespace(teacher=arm,forecasts=None,output=work))
        assert (out/'dataset.sha256').read_text().strip()==report[arm+'_sha256']
        assert (out/'complete').read_text().strip()=='387 steps'
        root.mkdir(parents=True,exist_ok=True)
        for file in (out/'adapter').iterdir():
            if not file.is_file():continue
            target=root/'adapter'/file.name
            target.parent.mkdir(exist_ok=True)
            if not target.exists():
                tmp=target.with_suffix(target.suffix+'.tmp')
                shutil.copy2(file,tmp)
                tmp.replace(target)
            assert sha(target.read_bytes())==sha(file.read_bytes())
        v.save(root/'dataset.json',report)
    elif mode=='evaluate':
        assert json.loads((root/'dataset.json').read_text())==report
        v.ADAPTER=root/'adapter'
        v.OUT=root/'validation'
        v.OUT.mkdir(exist_ok=True)
        manifest=dict(adapter=sha((v.ADAPTER/'adapter_model.safetensors').read_bytes()),
                      validation=fingerprint(rows),revision=v.REV,code=sha(Path(v.__file__).read_bytes()))
        lock=v.OUT/'manifest.json'
        if lock.exists():
            assert json.loads(lock.read_text())==manifest
        else:
            assert not list(v.OUT.glob('*.json'))
            v.save(lock,manifest)
        generated={item['id']:item['probability'] for model,item in v.generate(rows) if model=='student'}
        assert set(generated)=={r['checkpoint_id'] for r in rows}
        v.save(root/'predictions.json',generated)
        if all((ROOT/a/'predictions.json').exists() for a in ARMS):
            for a in ARMS:
                assert json.loads((ROOT/a/'dataset.json').read_text())==report
            result=score(rows,*(json.loads((ROOT/a/'predictions.json').read_text()) for a in ARMS))
            v.save(ROOT/'scores.json',result)
            print(json.dumps(result['all'],indent=2))
    else:
        raise ValueError(mode)

if __name__=='__main__':
    main(sys.argv[1],sys.argv[2])
