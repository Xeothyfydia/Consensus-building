"""Matched validation framing study."""
import sys,os,json,gzip,hashlib,re,zipfile,fcntl
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import validate as v
OUT=Path.home()/'forecast-results/a40-framing-v1'
paths={'old':D.parent/'reproducibility-v1/adapter','fresh':D.parent/'e17b/fresh'}
weights={'old':'716caddb996332ce4c27a64610c808df150b0638c6495818fd5ce2f89021c1c8',
         'fresh':'eb540ed4f1ec3fe29d54b6175356bb9fcb6bb79863cc9abe381af2e1a2ab45ac'}
import e40
from decimal import Decimal
arms={a+'_'+k:[a,k] for a in paths for k in 'BCDA'}
guide=" Start from the crowd probability. Keep it unless specific evidence justifies a change. Scale any adjustment to the strength of that evidence."
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def once(f,x):
    if not f.exists():v.save(f,x)
    assert json.loads(f.read_text())==x,f
def prepare():
    data,pairs,flags,h=e40.prepare()
    assert h=='8e21dff1d843028bde8f561ee9826efcd0e2fc3e15dff45c3536bdb4b67201c3'
    rows=[]
    for r,p,flag in zip(data,pairs['hidden'],flags,strict=True):
        system,u=p['messages']
        head,end=u['content'].split(e40.FIELD+'unavailable')
        assert end=='\n\n'+e40.END
        c=r['crowd_probability']
        q=format(Decimal(str(c)),'f')
        row=dict(id=r['checkpoint_id'],family=r['family'],event=r['event_key'],crowd=c,indirect=flag)
        for k in 'ABCD':
            body=head+e40.FIELD+('unavailable' if k=='A' else q)
            instruction=e40.END.split('\n')[0]+(guide if k in 'CD' else '')
            tail=e40.END.split('\n',1)[1]
            if k=='D':
                tail=tail.split('PROBABILITY:')[0]+'ADJUSTMENT: <signed decimal change to add to the crowd probability, between -1 and +1. Use +0.03 for a three percentage point increase, -0.03 for a three point decrease, or 0 for no change>'
            row[k]=[system,dict(role='user',content=body+'\n\n'+instruction+'\n'+tail)]
        assert row['C'][1]['content'].replace(guide,'')==row['B'][1]['content']
        rows.append(row)
    return rows

def parse(answer,ended,k,c):
    if not ended:return None
    field='ADJUSTMENT' if k=='D' else 'PROBABILITY'
    matches=re.findall(r'(?m)^(?:PROBABILITY|ADJUSTMENT):',answer)
    m=re.search(r'(?m)^'+field+r':[ \t]*([+-]?(?:\d+(?:\.\d+)?|\.\d+))\s*\Z',answer)
    if not m or len(matches)!=1:return None
    n=Decimal(m[1])
    if k=='D':
        if abs(n)>1:return None
        n+=Decimal(str(c))
        return float(min(1,max(0,n)))
    return float(n) if 0<=n<=1 else None

def verify(batch,answers,k):
    for r,t in zip(batch,answers,strict=True):
        assert t['id']==r['id'] and type(t['cutoff'])==bool
        assert t['p']==parse(t['answer'],not t['cutoff'],k,r['crowd'])

def score(rows,pred,labels):
    c=np.array([r['crowd'] for r in rows])
    y=np.array([labels[r['event']] for r in rows])
    ps={a:np.array([p[r['id']]['p'] for r in rows],float) for a,p in pred.items()}
    report={'behavior':{}}
    for a,p in ps.items():
        sign=np.sign(np.round(p-c,12))*(2*y-1)
        report['behavior'][a]=dict(parsed=int(np.isfinite(p).sum()),unchanged=int(sum(sign==0)),
            correct=int(sum(sign>0)),wrong=int(sum(sign<0)),cutoffs=sum(t['cutoff'] for t in pred[a].values()))
    for name,mask in [('crowd_fallback',np.ones(len(c),bool)),('common_valid',np.isfinite(list(ps.values())).all(0)),
                      ('BC_valid',np.isfinite([ps[a] for a in ps if a[-1] in 'BC']).all(0)),
                      ('no_proxy',np.array([not r['indirect'] for r in rows]))]:
        if not mask.any():continue
        fam,idx=np.unique([r['family'] for r,b in zip(rows,mask) if b],return_inverse=True)
        sizes=np.bincount(idx)
        w=np.random.default_rng(42).multinomial(len(fam),[1/len(fam)]*len(fam),10000)
        group=report[name]=dict(n=int(mask.sum()),families=len(fam))
        for mode in ('family','checkpoint'):
            vals={}
            for a,p in dict(crowd=c,**ps).items():
                if name=='BC_valid' and a!='crowd' and a[-1] not in 'BC':continue
                loss=(np.where(np.isfinite(p),p,c)-y)**2
                totals=np.bincount(idx,weights=loss[mask])
                if mode=='family':totals=totals/sizes
                den=sizes if mode=='checkpoint' else np.ones(len(fam))
                vals[a]=np.r_[totals.sum()/den.sum(),(w@totals)/(w@den)]
            def interval(x):return [float(x[0]),*np.quantile(x[1:],[.025,.975]).tolist()]
            gains={}
            for a in paths:
                for i,j in [('C','B'),('D','C'),('B','A'),('D','B')]:
                    l,h=a+'_'+i,a+'_'+j
                    if l in vals and h in vals:gains[l+'_vs_'+j]=interval(vals[h]-vals[l])
            for a in vals:
                if a!='crowd':gains[a+'_vs_crowd']=interval(vals['crowd']-vals[a])
            for k in 'ABCD':
                if 'old_'+k in vals:gains['fresh_vs_old_'+k]=interval(vals['old_'+k]-vals['fresh_'+k])
            group[mode]=dict(brier={a:float(b[0]) for a,b in vals.items()},gain95=gains)
    return report
def check_adapters():
    for a,path in paths.items():
        assert sha(path/'adapter_model.safetensors')==weights[a],a
        assert sha(path/'adapter_config.json')=='1627e06c2ababd103d34c987601834257ba0a411c60866c6fc46d12c00633849'
def main():
    rows=prepare()
    assert digest(rows)=="8c50d081d180de60a55ab9c2a89dfc1d4aacdcbce436e0a1a036e9f8bf354b3f"
    if "--cpu" in sys.argv: check_adapters();print(digest(rows));return
    check_adapters()
    import torch,transformers,peft
    assert 'A40' in torch.cuda.get_device_name()
    assert peft.__version__=='0.19.1'
    print('A40 verified. Both adapters verified. 499 cases, 3992 forecasts.',flush=True)
    if '--check' in sys.argv:return
    OUT.mkdir(parents=True,exist_ok=True)
    lock=open(OUT/'run.lock','a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    manifest=dict(arms=arms,model=v.MODEL,revision=v.REV,weights=weights,code=sha(Path(__file__)),parser=sha(Path(v.__file__)),
                  prompts=digest(rows),torch=str(torch.__version__),transformers=transformers.__version__,peft=peft.__version__,
                  gpu=torch.cuda.get_device_name(),cuda=torch.version.cuda,batch=6,max_new_tokens=512,thinking=False,sample=False)
    once(OUT/'manifest.json',manifest)
    model=None
    pred={}
    files=['manifest.json']
    done=0
    for a in arms:
        adapter,style=arms[a]
        output=[]
        for i in range(0,len(rows),6):
            batch=rows[i:i+6]
            f=OUT/f'{a}-{i:03}.json'
            if not f.exists():
                if model is None:
                    assert torch.cuda.mem_get_info()[0]>12*2**30,'Free GPU memory by shutting down unused kernels'
                    tok=transformers.AutoTokenizer.from_pretrained(v.MODEL,revision=v.REV,padding_side='left')
                    base=transformers.AutoModelForImageTextToText.from_pretrained(v.MODEL,revision=v.REV,dtype=torch.bfloat16)
                    model=peft.PeftModel.from_pretrained(base,paths['old'],adapter_name='old')
                    model.load_adapter(paths['fresh'],adapter_name='fresh')
                    model.to('cuda').eval()
                    eos=base.generation_config.eos_token_id
                    stops=set(eos if isinstance(eos,list) else [eos])
                    limit=base.config.get_text_config().max_position_embeddings
                if model.active_adapter!=adapter:model.set_adapter(adapter)
                model.eval()
                assert model.active_adapter==adapter
                text=[tok.apply_chat_template(r[style],tokenize=False,enable_thinking=False,add_generation_prompt=True) for r in batch]
                x=tok(text,padding=True,truncation=False,add_special_tokens=False,return_token_type_ids=False,return_tensors='pt').to('cuda')
                assert x.input_ids.shape[1]+512<=limit
                with torch.inference_mode():
                    seq=model.generate(**x,do_sample=False,max_new_tokens=512,pad_token_id=tok.pad_token_id)
                answers=[]
                for r,ids in zip(batch,seq[:,x.input_ids.shape[1]:].tolist(),strict=True):
                    answer=tok.decode(ids,skip_special_tokens=True)
                    ended=bool(stops.intersection(ids))
                    answers.append(dict(id=r['id'],answer=answer,cutoff=not ended,p=parse(answer,ended,style,r['crowd'])))
                verify(batch,answers,style)
                once(f,answers)
            answers=json.loads(f.read_text())
            verify(batch,answers,style)
            output.extend(answers)
            done+=len(batch)
            print(a,done,'/3992 saved',flush=True)
            if '--smoke' in sys.argv:return
        once(OUT/(a+'.json'),output)
        files.append(a+'.json')
        pred[a]={t['id']:t for t in output}
    once(OUT/'freeze.json',{n:sha(OUT/n) for n in files})
    label=D.parent/'validation_labels_DO_NOT_PROMPT.json'
    assert sha(label)=='f37af6dff281bf90a750795dccba518e13ff1bbaa7c5c6eaaa364473601b17bd'
    report=score(rows,pred,json.loads(label.read_text()))
    once(OUT/'scores.json',report)
    with zipfile.ZipFile(OUT/'framing.tmp','w',zipfile.ZIP_DEFLATED) as z:
        for f in files+['freeze.json','scores.json']:z.write(OUT/f,f)
        z.write(__file__,'run.py')
    (OUT/'framing.tmp').replace(OUT/'framing.zip')
    print(json.dumps(report['crowd_fallback'],indent=2),OUT/'framing.zip')
if __name__=='__main__':main()
