"""Post-test ungated OAKD replication, using the original conservative prompt."""
import sys, fcntl
from routed import D, v, de, pair, load, score, sha, once, MODEL, REV
from pathlib import Path
import numpy as np
import json, zipfile
OUT=v.ROOT/'a40-oakd-full-v1'
expected={'adapter_model.safetensors':'007d852b282177ec54d60a3026b960d84659e17e6a68179c05d8bc2aa2a266b2',
          'adapter_config.json':'1627e06c2ababd103d34c987601834257ba0a411c60866c6fc46d12c00633849'}

def inputs():
    import routed
    gated=routed.inputs()
    val={r['id']:r['variants']['full'] for r in pair.inputs()}
    test={r['id']:r['original' if r['route']=='full' else 'other'] for r in de.prepare() if r['cohort']=='primary'}
    for key,prompts,n,repeats in [('validation',val,324,221),('test',test,149,103)]:
        rows=gated[key]
        assert len(rows)==len(prompts)==n and set(prompts)=={r['id'] for r in rows}
        assert sum(r['messages']!=prompts[r['id']] for r in rows)==repeats
        for row in rows:
            old=row['messages']
            new=prompts[row['id']]
            assert old[0]==new[0]
            def parts(msg):
                head,rest=msg[1]['content'].split('HARD NUMBERS\n')
                guide,rest=rest.split('\n\n',1)
                block,end=rest.split('\n\nThe crowd probability for Yes is ')
                return (head,guide,end),block
            assert parts(old)[0]==parts(new)[0] and parts(new)[1].startswith('- ')
            row['messages']=new
    return gated

def compare(groups,predictions):
    out={}
    for split,file,baseline,n in [('validation',v.HERE/'validation_labels_DO_NOT_PROMPT.json',.10970888567496392,30),
                                  ('test',de.b.D/'outcomes.json',.20433070483193277,34)]:
        rows=groups[split]
        full=predictions[split]
        cap={}
        for r in rows:
            a=full[r['id']]
            c=r['crowd']
            limit=.2*c*(1-c)
            p=a['probability']
            cap[r['id']]=dict(a,probability=None if p is None else float(np.clip(p,c-limit,c+limit)))
        result=score(rows,dict(full=full,full_cap5=cap),load(file))
        assert result['families']==n and abs(result['family']['brier']['crowd']-baseline)<1e-12
        out[split]=result
    return out

def adapter_check():
    folder=D/'oakd_adapter'
    for f,h in expected.items():
        assert sha(folder/f)==h, f
    return folder,expected

def run(groups):
    adapter,hashes=adapter_check()
    import torch, transformers, peft
    assert torch.cuda.device_count()==1 and 'A40' in torch.cuda.get_device_name(0)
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
    (OUT/'partial.zip').replace(OUT/'oakd-full.zip')
    print(json.dumps(report,indent=2))

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    groups=inputs()
    dummy={s:{r['id']:dict(probability=None,cutoff=True) for r in rows} for s,rows in groups.items()}
    for s,r in compare(groups,dummy).items():
        assert r['family']['gain95']['full_vs_crowd']==[0,0,0]
        print(s,r['n'],r['families'],r['family']['brier']['crowd'])
    if sys.argv[1]=='check': sys.exit()
    adapter_check()
    import torch, peft, transformers
    assert torch.cuda.device_count()==1 and 'A40' in torch.cuda.get_device_name(0)
    print('Verified A40 and OAKD weights. 473 forecasts.')
    if sys.argv[1]=='run':
        OUT.mkdir(exist_ok=True,parents=True)
        with (OUT/'lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if not (OUT/'oakd-full.zip').exists(): run(groups)
            print(OUT/'oakd-full.zip')
