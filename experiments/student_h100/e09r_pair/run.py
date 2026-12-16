"""Matched validation only. No training or test access."""
import json,sys,os,hashlib,zipfile
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import a40_e09m as m
from a40_e09m import v
ROOT=v.ROOT/'fresh-history-2b-v1'
OUT=v.ROOT/'e09r-paired-v1'
NAMES=['crowd']+[a+'_'+k for a in ('old','fresh') for k in ('full','removed','P','R')]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def inputs():
    rows=m.prepare()
    originals={r['id']:r['variants']['A'] for r in m.old.prepare()}
    for r in rows:
        r['variants']['full']=originals[r['id']]
        assert r['variants']['full'][0]==r['variants']['removed'][0]
    assert len(rows)==len(originals)==324 and sum(r['repeated'] for r in rows)==221
    return rows

def adapters():
    manifest=json.loads((ROOT/'manifest.json').read_text())
    assert manifest['train']=='f71cee7cf765b3c5d7aea2c7b4774c4d260daafac90cd5df400896748e245b48'
    assert manifest['revision']==v.REV and manifest['code']==[
        'ea1e5e8fdd8826bf842fac19328d73e17246c05f5f0a96ad208fc7228b65a7c0',
        sha(D.parent/'train.py'),sha(D.parent/'validate.py')]
    paths={'old':m.ADAPTER,'fresh':ROOT/'adapter'}
    files=['adapter_model.safetensors','adapter_config.json']
    hashes={a:{f:sha(p/f) for f in files} for a,p in paths.items()}
    assert hashes['fresh']==json.loads((ROOT/'trained.json').read_text())
    assert hashes['old']['adapter_model.safetensors']!=hashes['fresh']['adapter_model.safetensors']
    return paths,hashes

def score(rows,pred,labels):
    scores={}
    for key,g in {'all':rows,'without_brazil':[r for r in rows if r['family']!='brazil-elections-2026'],
                  'changed':[r for r in rows if not r['repeated']],'repeated':[r for r in rows if r['repeated']]}.items():
        families,ix,n=np.unique([r['family'] for r in g],return_counts=True,return_inverse=True)
        sums=np.zeros((len(n),len(NAMES)))
        parsed={k:0 for k in NAMES[1:]}
        for j,r in enumerate(g):
            ps={'crowd':r['crowd']}
            for a in ('old','fresh'):
                for k in ('full','removed'):
                    ps[a+'_'+k]=pred[r['id'],a,k]
                ps[a+'_P']=r['crowd'] if r['repeated'] else ps[a+'_full']
                ps[a+'_R']=ps[a+'_removed'] if r['repeated'] else ps[a+'_full']
            for i,k in enumerate(NAMES):
                p=ps[k]
                if i: parsed[k]+=int(p is not None)
                sums[ix[j],i]+=((r['crowd'] if p is None else p)-labels[r['event']])**2
        s=scores[key]=dict(n=len(g),families=len(n),parsed=parsed)
        draws=np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
        for mode,x,w in [('family',sums/n[:,None],np.ones(len(n))),('checkpoint',sums,n)]:
            b=x.sum(0)/w.sum()
            boot=(draws@x)/(draws@w)[:,None]
            gains={}
            for i,k in enumerate(NAMES):
                for j,other in enumerate(NAMES[:i]):
                    gains[k+'_vs_'+other]=[float(b[j]-b[i]),*np.quantile(boot[:,j]-boot[:,i],[.025,.975]).tolist()]
            s[mode]=dict(brier=dict(zip(NAMES,b.tolist())),gain95=gains)
    return scores

def check(rows):
    labels=json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    with zipfile.ZipFile(v.HERE/'e09m/e09m.zip') as z:
        data={x['id']:x['p'] for f in z.namelist() if f.endswith('-removed.json') for x in json.loads(z.read(f))}
    pred={(r['id'],a,k):r['full'] if k=='full' else data[r['id']] for r in rows for a in ['old','fresh'] for k in ['full','removed']}
    ref=json.loads((v.HERE/'e09r/scores.json').read_text())
    for key,s in score(rows,pred,labels).items():
        for mode in ['family','checkpoint']:
            for a,b in [('old_R','E09R'),('old_P','E09P'),('fresh_R','E09R'),('fresh_P','E09P')]:
                np.testing.assert_allclose(s[mode]['gain95'][a+'_vs_crowd'],ref[key][mode]['gain95'][b+'_vs_crowd'],atol=1e-12)
            assert s[mode]['gain95']['fresh_R_vs_old_R']==[0.,0.,0.]
    print('CPU check passed: archived E09P and E09R reproduced with identical-adapter control.')

def run(rows,paths,hashes):
    import torch,transformers,peft
    assert os.getenv('SLURM_JOB_ID') and torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name()
    OUT.mkdir(parents=True,exist_ok=True)
    meta=dict(model=v.MODEL,revision=v.REV,adapters=hashes,code=sha(Path(__file__)),prompts=m.digest(rows),
              torch=str(torch.__version__),transformers=transformers.__version__,peft=peft.__version__)
    manifest=OUT/'manifest.json'
    if not manifest.exists():v.save(manifest,meta)
    assert json.loads(manifest.read_text())==meta
    tok=transformers.AutoTokenizer.from_pretrained(v.MODEL,revision=v.REV,padding_side='left')
    base=transformers.AutoModelForImageTextToText.from_pretrained(v.MODEL,revision=v.REV,dtype=torch.bfloat16)
    model=peft.PeftModel.from_pretrained(base,paths['old'],adapter_name='old')
    model.load_adapter(paths['fresh'],adapter_name='fresh')
    model.to('cuda').eval()
    eos=base.generation_config.eos_token_id
    stops=set(eos if isinstance(eos,list) else [eos])
    pred={}
    files=[manifest]
    for a in paths:
        model.set_adapter(a)
        model.eval()
        assert model.active_adapter==a
        for k in ['full','removed']:
            for i,batch in enumerate(m.batches(rows)):
                f=OUT/f'{a}-{k}-{i:03}.json'
                files.append(f)
                if not f.exists():
                    text=[tok.apply_chat_template(r['variants'][k],tokenize=False,enable_thinking=False,add_generation_prompt=True) for r in batch]
                    x=tok(text,padding=True,add_special_tokens=False,return_token_type_ids=False,return_tensors='pt').to('cuda')
                    with torch.inference_mode():
                        seq=model.generate(**x,do_sample=False,max_new_tokens=512,pad_token_id=tok.pad_token_id)
                    answers=[]
                    for r,ids in zip(batch,seq[:,x.input_ids.shape[1]:].tolist(),strict=True):
                        answer=tok.decode(ids,skip_special_tokens=True)
                        ended=bool(stops.intersection(ids))
                        answers.append(dict(id=r['id'],answer=answer,cutoff=not ended,p=v.parse(answer,ended)))
                    v.save(f,answers)
                for r,t in zip(batch,json.loads(f.read_text()),strict=True):
                    assert t['id']==r['id'] and t['p']==v.parse(t['answer'],not t['cutoff'])
                    pred[r['id'],a,k]=t['p']
                print(a,k,len(pred),'/1296 saved',flush=True)
    assert len(pred)==1296
    results=score(rows,pred,json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text()))
    v.save(OUT/'scores.json',results)
    with zipfile.ZipFile(OUT/'archive.tmp','w',zipfile.ZIP_DEFLATED) as z:
        for path in files+[OUT/'scores.json']:z.write(path,path.name)
    (OUT/'archive.tmp').replace(OUT/'e09r-paired.zip')
    print(json.dumps(results['all']['family']['brier'],indent=2))
    print(OUT/'e09r-paired.zip')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    rows=inputs()
    mode=sys.argv[1]
    if mode=='check': check(rows)
    else:
        paths,hashes=adapters()
        if mode=='run':run(rows,paths,hashes)
        else:
            assert mode=='preflight'
            from huggingface_hub import snapshot_download
            p=Path(snapshot_download(v.MODEL,revision=v.REV,local_files_only=True))
            assert (p/'config.json').is_file() and any(p.glob('*.safetensors'))
            print('Verified adapters, 324 pairs and offline model cache')
