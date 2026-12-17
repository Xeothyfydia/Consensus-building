"""Exploratory E18 follow-up. No fitting. Save every batch before scoring."""
import json, os, sys, zipfile
from pathlib import Path
import numpy as np
from experiment import MODEL, REV, DATAHASH, sha, once, v, de
from e09r_pair import run as pair
import e40
from decimal import Decimal

OUT = v.ROOT / 'e18-follow-v1'
def load(p):
    return json.loads(p.read_text())

def inputs():
    rows, variants, _, h = e40.prepare()
    assert h == '8e21dff1d843028bde8f561ee9826efcd0e2fc3e15dff45c3536bdb4b67201c3'
    neutral = [dict(id=r['checkpoint_id'], family=r['family'], crowd=r['crowd_probability'],
                    messages=[p['messages'][0],dict(p['messages'][1],content=p['messages'][1]['content'].replace(e40.FIELD+'unavailable',e40.FIELD+format(Decimal(str(r['crowd_probability'])),'f')))]) for r,p in zip(rows,variants['hidden'],strict=True)]
    assert de.digest(neutral)=='a872eb33a7c7fd72dd6c50c83c3151ca7416b1931447e400a34f8006431c08c0'
    routed = [dict(id=r['id'],family=r['family'],crowd=r['crowd'],
                   messages=r['variants']['removed' if r['repeated'] else 'full']) for r in pair.inputs()]
    raw = de.b.prepare()
    assert de.digest(raw)=='0cee6bbf6b5d01e1d0f06ab6f3a0264b2d8618321fcd87e02de084cfaed063cb'
    test = [r for r in raw if r['cohort']=='primary']
    assert len(test)==149 and sum(r['route']=='full' for r in test)==46
    groups={'validation_neutral':neutral,'validation_R':routed}
    for k,style in [('test_R','original'),('test_neutral','standard')]:
        groups[k]=[dict(id=r['id'],family=r['family'],crowd=r['crowd'],messages=r[style]) for r in test]
    for split in ('test','validation'):
        refs={r['id']:(r['family'],r['crowd']) for r in groups[split+'_neutral']}
        assert all(refs[r['id']]==(r['family'],r['crowd']) for r in groups[split+'_R'])
    for k,g in groups.items():
        assert len(g)==len({r['id'] for r in g})
        print(k,len(g),de.digest(g))
    return groups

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
        if name=='neutral':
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

def adapter_check(src):
    assert load(src/'done.json')=={'scores':sha(src/'scores.json')}, 'E18 incomplete'
    m=load(src/'manifest.json')
    assert (m['model'],m['revision'],m['training'])==(MODEL,REV,DATAHASH)
    adapter=src/'codex/adapter'
    assert (src/'codex/complete').read_text().strip()=='387 steps'
    hashes={k:sha(adapter/k) for k in ['adapter_model.safetensors','adapter_config.json']}
    assert hashes==load(src/'adapter.json')
    return adapter,hashes

def run(groups):
    adapter,hashes=adapter_check(Path(os.environ['FORECAST_SCRATCH'])/'e18-4b-v1')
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
    report={}
    for split,file in [('validation',v.HERE/'validation_labels_DO_NOT_PROMPT.json'),('test',de.b.D/'outcomes.json')]:
        labels=load(file)
        arms={k:predictions[split+'_'+k] for k in ['R','neutral']}
        report[split+'_paired']=score(groups[split+'_R'],arms,labels)
        if split=='validation':
            report['validation_499']=score(groups['validation_neutral'],{'neutral':arms['neutral']},labels)
    once(OUT/'scores.json',report)
    with zipfile.ZipFile(OUT/'partial.zip','w',zipfile.ZIP_DEFLATED) as z:
        for k in files+['freeze.json','scores.json']:z.write(OUT/k,k)
    with zipfile.ZipFile(OUT/'partial.zip') as z:assert z.testzip() is None
    (OUT/'partial.zip').replace(OUT/'e18-follow.zip')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    groups=inputs()
    if sys.argv[1]=='check':
        for key,g in groups.items():
            dummy={r['id']:dict(probability=None,cutoff=True) for r in g}
            result=score(g,dict(R=dummy,neutral=dummy),{r['id'].rsplit('@',1)[0]:0 for r in g})
            assert result['family']['gain95']['neutral_vs_R']==[0,0,0]
        print('CPU checks passed')
    elif sys.argv[1]=='run' and os.environ.get('SLURM_JOB_ID'):run(groups)
    else:raise ValueError('Use check or run under Slurm')
