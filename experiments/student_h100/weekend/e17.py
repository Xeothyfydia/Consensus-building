"""Locked E17. Outcome files are opened only after both prediction files freeze."""
import gzip, hashlib, json, os, subprocess, sys, zipfile
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from e09r_pair.run import adapters, sha, v, m
OUT=v.ROOT/'e17-weekend-v1'
BLOBS=['a579cf8ca360592df06414ecb5c7779794e46bfa','84002c562decfb37507ce2fc4aecb81c70d16084']
def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()

def inputs():
    with gzip.open(D/'blind.json.gz') as f:
        rows=json.load(f)
    assert digest(rows)=='fd766a43e48c17ec0856f5db9715495488c8367b207c006772996c240f232646'
    assert len({r['id'] for r in rows})==len(rows)==350
    lock=[json.loads(s) for s in (D/'blind.lock.jsonl').read_text().splitlines()]
    assert lock==[dict(id=r['id'],cohort=r['cohort'],route=r['route'],sha256=digest(r)) for r in rows]
    assert {f:sha(m.ADAPTER/f) for f in m.HASHES}==m.HASHES
    for blob in BLOBS:
        subprocess.run(['git','cat-file','-e',blob],cwd=D,check=True)
    return rows

def once(path,value):
    if not path.exists():
        v.save(path,value)
    assert json.loads(path.read_text())==value, path

def generate(rows):
    paths,hashes=adapters()
    assert hashes['old']==m.HASHES
    import torch,transformers,peft
    assert os.getenv('SLURM_JOB_ID') and torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name()
    OUT.mkdir(parents=True,exist_ok=True)
    meta=dict(model=v.MODEL,revision=v.REV,adapters=hashes,code=sha(Path(__file__)),prompts=digest(rows),
              torch=str(torch.__version__),transformers=transformers.__version__,peft=peft.__version__,
              gpu=torch.cuda.get_device_name(),cuda=torch.version.cuda,parser=sha(Path(v.__file__)),
              batch=6,max_new_tokens=512,thinking=False,sample=False)
    once(OUT/'manifest.json',meta)
    tok=transformers.AutoTokenizer.from_pretrained(v.MODEL,revision=v.REV,padding_side='left')
    base=transformers.AutoModelForImageTextToText.from_pretrained(v.MODEL,revision=v.REV,dtype=torch.bfloat16)
    model=peft.PeftModel.from_pretrained(base,paths['old'],adapter_name='old')
    model.load_adapter(paths['fresh'],adapter_name='fresh')
    model.to('cuda').eval()
    eos=base.generation_config.eos_token_id
    stops=set(eos if isinstance(eos,list) else [eos])
    limit=base.config.get_text_config().max_position_embeddings
    for a in ('old','fresh'):
        model.set_adapter(a)
        model.eval()
        assert model.active_adapter==a
        output=[]
        for i in range(0,len(rows),6):
            batch=rows[i:i+6]
            f=OUT/f'{a}-{i:03}.json'
            if not f.exists():
                text=[tok.apply_chat_template(r['messages'],tokenize=False,enable_thinking=False,add_generation_prompt=True) for r in batch]
                x=tok(text,padding=True,truncation=False,add_special_tokens=False,return_token_type_ids=False,return_tensors='pt').to('cuda')
                assert x.input_ids.shape[1]+512<=limit
                with torch.inference_mode():
                    seq=model.generate(**x,do_sample=False,max_new_tokens=512,pad_token_id=tok.pad_token_id)
                answers=[]
                for r,ids in zip(batch,seq[:,x.input_ids.shape[1]:].tolist(),strict=True):
                    answer=tok.decode(ids,skip_special_tokens=True)
                    ended=bool(stops.intersection(ids))
                    answers.append(dict(id=r['id'],answer=answer,cutoff=not ended,p=v.parse(answer,ended)))
                once(f,answers)
            answers=json.loads(f.read_text())
            verify(batch,answers)
            output.extend(answers)
            print(a,len(output),'/350 saved',flush=True)
        once(OUT/f'{a}.json',output)

def verify(rows,answers):
    for r,t in zip(rows,answers,strict=True):
        assert t['id']==r['id'] and type(t['cutoff']) is bool and t['p']==v.parse(t['answer'],not t['cutoff'])

def freeze(rows):
    files=[OUT/n for n in ('manifest.json','old.json','fresh.json')]+[D/'blind.json.gz',D/'blind.lock.jsonl',D/'PROTOCOL.md',Path(__file__)]
    frozen=OUT/'freeze.json'
    hashes={p.name:sha(p) for p in files}
    pred={}
    for a in ('old','fresh'):
        data=json.loads((OUT/f'{a}.json').read_text())
        verify(rows,data)
        pred[a]={t['id']:t for t in data}
    once(frozen,hashes)
    for p in files[:3]+[frozen]:
        p.chmod(0o444)
    assert {p.name:sha(p) for p in files}==hashes
    print('Both forecast files frozen',sha(frozen),flush=True)
    return files+[frozen],pred

def labels(rows):
    events={r['id'].rsplit('@',1)[0] for r in rows}
    reviews,extra=[json.loads(subprocess.check_output(['git','cat-file','blob',b],cwd=D)) for b in BLOBS]
    y={r['event_key']:r['label'] for r in reviews if r['event_key'] in events}
    assert len(y)==73 and len(events&extra.keys())==20
    for k in events&extra.keys():
        t=extra[k]
        y[k]=float(t['outcome_prices'][t['outcomes'].index('Yes')])
    assert set(y)==events and set(y.values())<={0,1}
    return y

def score(rows,pred,y):
    report={'outcome_blobs':BLOBS}
    for cohort in ('primary','overlap'):
        for numeric in (False,True):
            g=[r for r in rows if r['cohort']==cohort and (not numeric or r['numeric'])]
            fam,ix,n=np.unique([r['family'] for r in g],return_inverse=True,return_counts=True)
            draws=np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
            s=report[cohort+('_numeric' if numeric else '')]=dict(n=len(g),families=len(n),parsed={},cutoffs={})
            c=np.array([r['crowd'] for r in g])
            outcome=np.array([y[r['id'].rsplit('@',1)[0]] for r in g])
            p={'crowd':c}
            for a in pred:
                answers=[pred[a][r['id']] for r in g]
                s['parsed'][a]=sum(t['p'] is not None for t in answers)
                s['cutoffs'][a]=sum(t['cutoff'] for t in answers)
                p[a+'_R']=np.array([t['p'] if t['p'] is not None else r['crowd'] for r,t in zip(g,answers)])
                p[a+'_P']=np.where([r['route']=='full' for r in g],p[a+'_R'],c)
            for mode in ('family','checkpoint'):
                loss={}
                for a,x in p.items():
                    z=np.bincount(ix,weights=(x-outcome)**2)
                    w=n
                    if mode=='family':
                        z,w=z/n,np.ones_like(n)
                    loss[a]=(float(z.sum()/w.sum()),draws@z/(draws@w))
                gain={}
                for a,b in [(a,'crowd') for a in p if a!='crowd']+[('fresh_R','old_R'),('old_R','old_P'),('fresh_R','fresh_P')]:
                    gain[a+'_vs_'+b]=[loss[b][0]-loss[a][0],*np.quantile(loss[b][1]-loss[a][1],[.025,.975]).tolist()]
                s[mode]=dict(brier={a:x[0] for a,x in loss.items()},gain95=gain)
    return report

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    rows=inputs()
    print('350 locked inputs verified')
    if sys.argv[1:] == ['check']: sys.exit(0)
    assert sys.argv[1:]==['run']
    if not (OUT/'freeze.json').exists(): generate(rows)
    files,pred=freeze(rows)
    result=score(rows,pred,labels(rows))
    once(OUT/'scores.json',result)
    target=OUT/'e17.zip'
    with zipfile.ZipFile(OUT/'archive.tmp','w',zipfile.ZIP_DEFLATED) as z:
        for path in files+[OUT/'scores.json']: z.write(path,path.name)
    with zipfile.ZipFile(OUT/'archive.tmp') as z: assert z.testzip() is None
    (OUT/'archive.tmp').replace(target)
    print(result['primary']['family'],target)
