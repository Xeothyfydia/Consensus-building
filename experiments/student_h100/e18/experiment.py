"""Exploratory scale comparison. Run with --check, --cache, --train or --evaluate."""
import os,sys,hashlib,json,shutil
from pathlib import Path
from types import SimpleNamespace
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import train,validate as v
from cpu.calibration import training
from e17de import run as de

MODEL='Qwen/Qwen3.5-4B'
REV='851bf6e806efd8d0a36b00ddf55e13ccb7b8cd0a'
DATAHASH='0a0a7c81cb8d78eab9650deafd6203cb6f689232e87863ad8077f78b27070163'
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def prepare():
    # Same order, exclusions and original labels as job 721.
    g=training()
    with (D.parents[2]/'training_data/multi_checkpoint_teacher/train.jsonl').open() as stream:
        targets={r['checkpoint_id']:r['messages'][-1] for r in map(json.loads,stream)}
    assert len(targets)==2071 and all(t['role']=='assistant' for t in targets.values())
    ex=[(r['messages'],targets[r['checkpoint_id']]['content']) for r in g]
    assert len(ex)==2061 and hashlib.sha256(json.dumps(ex,ensure_ascii=False).encode()).hexdigest()==DATAHASH
    val=train.load_rows(train.DATA/'inputs.jsonl.gz','validation')
    raw=de.prepare()
    assert de.digest(raw)=='9491410c16a25050b5a6463ac957d2fc4d91840734f6945d4c1830fd3c407bd8'
    test=[dict(checkpoint_id=r['id'],family=r['family'],crowd_probability=r['crowd'],
          event_key=r['id'].rsplit('@',1)[0],messages=r['original' if r['route']=='full' else 'other'])
          for r in raw if r['cohort']=='primary']
    assert len(val)==499 and len(test)==149
    assert len({r['checkpoint_id'] for r in g+val+test})==2709
    assert len({r['family'] for r in test})==34
    assert not {r['family'] for r in test}&{r['family'] for r in g+val}
    print('Verified 2061 original Codex pairs, 499 validation and 149 exploratory test cases.')
    return ex,dict(validation=val,test=test)

def cache():
    from huggingface_hub import snapshot_download
    from transformers import AutoTokenizer,AutoConfig
    args=dict(repo_id=MODEL,revision=REV,allow_patterns=['*.json','*.safetensors','*.jinja','*.txt'])
    try:
        path=Path(snapshot_download(**args,local_files_only=True))
        check_weights(path)
    except (OSError,AssertionError,ValueError):
        path=Path(snapshot_download(**args,max_workers=2))
        check_weights(path)
    AutoTokenizer.from_pretrained(path,local_files_only=True)
    AutoConfig.from_pretrained(path,local_files_only=True)
    print('Offline cache verified',path)

def check_weights(path):
    assert path.name==REV
    for f in ['config.json','tokenizer.json','tokenizer_config.json','chat_template.jinja']:
        assert (path/f).stat().st_size>0
    index=json.loads((path/'model.safetensors.index.json').read_text())
    files=set(index['weight_map'].values())
    assert len(files)==2 and sum((path/f).stat().st_size for f in files)>=index['metadata']['total_size']

def once(path,obj):
    if path.exists():
        assert json.loads(path.read_text())==obj,path
    else:
        v.save(path,obj)

def score(split,rows,preds):
    assert sha(D/'references.json')=='f3c8306afa6c817be497822647ac8d909cef7ed4d6dda8f5e1fb76466fa8518e'
    refs=json.loads((D/'references.json').read_text())[split]
    labels=json.loads(((D.parent/'validation_labels_DO_NOT_PROMPT.json') if split=='validation' else de.b.D/'outcomes.json').read_text())
    keys=[r['checkpoint_id'] for r in rows]
    y=np.array([labels[r['event_key']] for r in rows])
    c=np.array([r['crowd_probability'] for r in rows])
    p={'crowd':c,'student2':np.array([refs[k] for k in keys])}
    report={'n':len(keys),'behavior':{}}
    for name in ('base','student'):
        arm=preds[name]
        assert set(arm)==set(keys)
        for k in keys:
            x=arm[k]
            assert x['id']==k and v.parse(x['answer'],not x['cutoff'])==x['probability']
        valid=np.array([arm[k]['probability'] is not None for k in keys])
        x=np.array([arm[k]['probability'] if ok else price for k,ok,price in zip(keys,valid,c)])
        p[name+'4']=x
        report['behavior'][name+'4']=dict(parsed=int(valid.sum()),cutoffs=sum(arm[k]['cutoff'] for k in keys),
            exact=int(((x==c)&valid).sum()),helped=int(((x-y)**2<(c-y)**2).sum()),hurt=int(((x-y)**2>(c-y)**2).sum()))
    fam,idx,n=np.unique([r['family'] for r in rows],return_inverse=True,return_counts=True)
    report['families']=len(n)
    draws=np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
    for mode,w in [('family',np.ones(len(n))),('checkpoint',n)]:
        loss={a:np.bincount(idx,weights=(x-y)**2)/n for a,x in p.items()}
        brier={a:float(np.average(x,weights=w)) for a,x in loss.items()}
        gains={}
        for a in ('crowd','base4','student2'):
            diff=loss[a]-loss['student4']
            gains[a]=[brier[a]-brier['student4'],*np.quantile((draws@(w*diff))/(draws@w),[.025,.975])]
        report[mode]=dict(brier=brier,student4_gain95=gains)
    return report

def main(mode):
    if not __debug__: raise RuntimeError('Enable Python assertions')
    examples,groups=prepare()
    if mode=='--check':return
    if mode=='--cache':return cache()
    assert mode in ('--train','--evaluate')
    import torch,transformers,peft
    assert torch.cuda.is_available() and 'H100' in torch.cuda.get_device_name(0)
    out=Path(os.environ['FORECAST_SCRATCH'])/'e18-4b-v1'
    out.mkdir(exist_ok=True)
    once(out/'manifest.json',dict(model=MODEL,revision=REV,training=DATAHASH,inputs=de.digest(groups),
        code=[sha(Path(f)) for f in (__file__,train.__file__,v.__file__)],
        torch=str(torch.__version__),peft=peft.__version__,transformers=transformers.__version__))
    if mode=='--train':
        train.run(SimpleNamespace(output=out,teacher='codex'),examples=examples,model_id=MODEL,revision=REV)
        return
    adapter=out/'codex/adapter'
    assert (out/'codex/complete').read_text().strip()=='387 steps'
    once(out/'adapter.json',{k:sha(adapter/k) for k in ['adapter_config.json','adapter_model.safetensors']})
    predictions={}
    for split,rows in groups.items():
        folder=out/split
        folder.mkdir(exist_ok=True)
        arms=predictions[split]={'base':{},'student':{}}
        for name,item in v.generate(rows,model_id=MODEL,revision=REV,adapter=adapter,out=folder,batch_size=6):
            arms[name][item['id']]=item
        assert all(len(x)==len(rows) for x in arms.values())
    once(out/'freeze.json',{s:de.digest(a) for s,a in predictions.items()})
    scores={s:score(s,g,predictions[s]) for s,g in groups.items()}
    v.save(out/'scores.json',scores)
    dest=v.ROOT/'e18-4b-v1'
    dest.mkdir(exist_ok=True,parents=True)
    for f in ('manifest.json','freeze.json','adapter.json','scores.json'):
        once(dest/f,json.loads((out/f).read_text()))
    for k in ('adapter_config.json','adapter_model.safetensors'):
        if not (dest/k).exists():shutil.copy2(adapter/k,dest/k)
        assert sha(dest/k)==sha(adapter/k)
    for s,a in predictions.items():once(dest/(s+'.json'),a)
    print(json.dumps(scores,indent=2))
    once(out/'done.json',{'scores':sha(dest/'scores.json')})

if __name__=='__main__':main(sys.argv[1])
