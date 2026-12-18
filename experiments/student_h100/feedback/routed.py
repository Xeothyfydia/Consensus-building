"""Exploratory E09R replication. References from H100 archives at 8aa41c22."""
import json, sys, os, zipfile
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'e18'))
from experiment import sha, once, v, de
from e09r_pair import run as pair
MODEL, REV = v.MODEL, v.REV
OUT = v.ROOT/'feedback-e09r-v1'

def load(path):
    return json.loads(path.read_text())

def inputs():
    val=[dict(id=r['id'], family=r['family'], crowd=r['crowd'],
              messages=r['variants']['removed' if r['repeated'] else 'full']) for r in pair.inputs()]
    test=[dict(id=r['id'],family=r['family'],crowd=r['crowd'],messages=r['original'])
          for r in de.b.prepare() if r['cohort']=='primary']
    assert de.digest(val)=='c797093cd8b9084022eb746b4c67ef52e97bfd26b2fb5fa1cdf70206af401333'
    assert de.digest(test)=='365642d6ef7bd5356e9eb75f3f1537118a4127d97824b87b8c08ba1e3d0846ef'
    assert sha(D/'references.json')=='72f7d69867ea980b8864a7d3a0b745194419c1f6e223e96de7377727500ca1c9'
    return dict(validation=val,test=test)

def adapter_check(src):
    saved=load(src/'trained.json')
    assert saved['steps']==387 and load(src/'manifest.json')['revision']==REV
    adapter=src/'adapter'
    hashes={k:sha(adapter/k) for k in ['adapter_model.safetensors','adapter_config.json']}
    assert hashes['adapter_model.safetensors']==saved['adapter']
    return adapter,hashes

def score(rows,arms,labels):
    c=np.array([r['crowd'] for r in rows])
    y=np.array([labels[r['id'].rsplit('@',1)[0]] for r in rows])
    _,i,n=np.unique([r['family'] for r in rows],return_inverse=True,return_counts=True)
    draws=np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
    loss={'crowd':(c-y)**2}
    report=dict(n=len(c),families=len(n),behavior={})
    for name,arm in arms.items():
        a=[arm[r['id']] for r in rows]
        valid=np.array([x['probability'] is not None for x in a])
        p=np.array([x['probability'] if ok else price for x,ok,price in zip(a,valid,c)])
        s=np.sign((p-c).round(12))
        report['behavior'][name]=dict(parsed=int(valid.sum()),cutoffs=sum(x['cutoff'] for x in a),
            down=int((s<0).sum()),up=int((s>0).sum()),holds=int(((s==0)&valid).sum()),
            correct=int((s*(2*y-1)>0).sum()),wrong=int((s*(2*y-1)<0).sum()))
        loss[name]=(p-y)**2
        if name=='feedback':
            loss['adaptive5']=(c+.20*s*c*(1-c)-y)**2
    for mode,w in [('family',np.ones(len(n))),('checkpoint',n)]:
        estimates={}
        for k,x in loss.items():
            b=np.bincount(i,weights=x)/n*w
            estimates[k]=np.r_[b.sum()/w.sum(),(draws@b)/(draws@w)]
        gains={}
        for j,k in enumerate(estimates):
            for ref in list(estimates)[:j]:
                d=estimates[ref]-estimates[k]
                gains[k+'_vs_'+ref]=[float(d[0]),*np.quantile(d[1:],[.025,.975]).tolist()]
        report[mode]=dict(brier={k:float(x[0]) for k,x in estimates.items()},gain95=gains)
    return report

def run(groups):
    adapter,hashes=adapter_check(v.ROOT/'feedback-2b-v1')
    import torch, transformers, peft
    assert torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name(0)
    once(OUT/'manifest.json',dict(model=MODEL,revision=REV,adapter=hashes,inputs=de.digest(groups),
        code=sha(Path(__file__)),batch=6,thinking=False,max_new_tokens=512,sample=False,
        torch=str(torch.__version__),transformers=transformers.__version__,peft=peft.__version__))
    tok=transformers.AutoTokenizer.from_pretrained(MODEL,revision=REV,padding_side='left')
    base=transformers.AutoModelForImageTextToText.from_pretrained(MODEL,revision=REV,dtype=torch.bfloat16)
    model=peft.PeftModel.from_pretrained(base,adapter).to('cuda').eval()
    eos=base.generation_config.eos_token_id
    stops=set(eos if isinstance(eos,list) else [eos])
    predictions={}
    for key,g in groups.items():
        arm=predictions[key]={}
        for j in range(0,len(g),6):
            batch=g[j:j+6]
            path=OUT/f'{key}-{j}.json'
            if not path.exists():
                prompts=[tok.apply_chat_template(r['messages'],tokenize=False,enable_thinking=False,
                         add_generation_prompt=True) for r in batch]
                x=tok(prompts,padding=True,add_special_tokens=False,return_token_type_ids=False,return_tensors='pt').to('cuda')
                with torch.inference_mode():
                    seq=model.generate(**x,do_sample=False,max_new_tokens=512,pad_token_id=tok.pad_token_id)
                answers=[]
                for r,ids in zip(batch,seq[:,x.input_ids.shape[1]:].tolist(),strict=True):
                    answer=tok.decode(ids,skip_special_tokens=True)
                    ended=bool(stops.intersection(ids))
                    answers.append(dict(id=r['id'],answer=answer,cutoff=not ended,probability=v.parse(answer,ended)))
                once(path,answers)
            for r,a in zip(batch,load(path),strict=True):
                assert r['id']==a['id'] and a['probability']==v.parse(a['answer'],not a['cutoff'])
                arm[r['id']]=a
            print(key,len(arm),'/',len(g),'saved')
    once(OUT/'predictions.json',predictions)
    files=['manifest.json','predictions.json']
    once(OUT/'freeze.json',{k:sha(OUT/k) for k in files})
    report=compare(groups,predictions)
    once(OUT/'scores.json',report)
    with zipfile.ZipFile(OUT/'partial.zip','w',zipfile.ZIP_DEFLATED) as z:
        for k in files+['freeze.json','scores.json']:z.write(OUT/k,k)
    with zipfile.ZipFile(OUT/'partial.zip') as z:assert z.testzip() is None
    (OUT/'partial.zip').replace(OUT/'feedback-e09r.zip')
    print(json.dumps(report,indent=2))


def compare(groups,predictions):
    refs=load(D/'references.json')
    report={}
    for split,file in [('validation',v.HERE/'validation_labels_DO_NOT_PROMPT.json'),('test',de.b.D/'outcomes.json')]:
        g=groups[split]
        arms=dict(**refs[split],feedback=predictions[split])
        assert all(set(a)=={r['id'] for r in g} for a in arms.values())
        report[split]=score(g,arms,load(file))
        b=report[split]['family']['brier']
        expected=(.10836508631637806,.10963221389772727) if split=='validation' else (.2067778263305322,.20450217903711487)
        assert np.allclose([b['old'],b['fresh']],expected,rtol=0,atol=1e-12),b
    return report

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    groups=inputs()
    if sys.argv[1]=='check':
        dummy={k:{r['id']:dict(probability=None,cutoff=True) for r in g} for k,g in groups.items()}
        for split,r in compare(groups,dummy).items():
            assert r['family']['gain95']['feedback_vs_crowd']==[0,0,0]
            print(split,r['n'],r['families'],r['family']['brier'])
        print('Reference scores and fallback verified')
    elif sys.argv[1]=='run' and os.environ.get('SLURM_JOB_ID'): run(groups)
    else: raise ValueError('Use check or run under Slurm')
