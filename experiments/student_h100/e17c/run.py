"""Post-hoc E17C. Change training prompt while holding job 931 targets fixed."""
import gzip, json, os, re, subprocess, sys, zipfile, fcntl
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from cpu.calibration import training
from e19b.precision import exact,QUOTE
from fresh_student import run as fit
from fresh_student.run import digest,lock,train,v,codex_pairs
import e40
OUT=v.ROOT/'e17c-2b-v1'

def prepare():
    assert digest(Path(train.__file__))=='c24670c8242a4299dd89d9af745854f845ed010be2335d79a290d13b8e7864a5'
    assert digest(Path(v.__file__))=='a8ee5177a1c9cdde765096a2f36f5c462968ad5fccda57f4173b2ad76578e319'
    subprocess.run([sys.executable,str(fit.DATA/'verify.py')],check=True)
    assert digest(fit.DATA/'train.jsonl')==fit.EXPECTED
    targets=list(map(json.loads,(fit.DATA/'train.jsonl').read_text().splitlines()))
    assert digest(D/'blind.json.gz')=='c27a27f14efc52bb719c3dedc50467193b1c7943b2a098d7997fe7bb7c062e47'
    rows=json.loads(gzip.decompress((D/'blind.json.gz').read_bytes()))
    assert len(rows)==len({r['id'] for r in rows})==350
    assert sum(r['cohort']=='primary' for r in rows)==149
    source=training()
    assert not {r['family'] for r in rows}&{t['family'] for t in source}
    assert not {r['id'].rsplit('@',1)[0] for r in rows}&{t['event_key'] for t in source}
    examples=[]
    changed=0
    for r,t in zip(source,targets,strict=True):
        assert r['checkpoint_id']==t['checkpoint_id'] and r['family']==t['family'] and t['split']=='train'
        msgs=exact(r)['messages']
        changed+=msgs!=r['messages']
        assert msgs[0]==rows[0]['messages'][0]
        # Reproduce the fresh teacher packet from the same evidence, including dated fallback.
        pre,price,rest=re.split(r'\nAs of \d{4}-\d\d-\d\d, the crowd probability is (\d\.\d+)\.\n',msgs[1]['content'])
        facts,p,_=re.split(r'The crowd probability for Yes is (\d\.\d+)\.',rest)
        assert price==p and float(price)==r['crowd_probability']
        facts=facts.strip()
        if facts:
            if facts.startswith('HARD NUMBERS\nThe hard numbers'):
                facts=facts.split('\n\n',1)[1]
            else:
                assert facts.startswith('Additional dated evidence:\n')
                facts=facts.split('\n',1)[1]
            facts='HARD NUMBERS\n'+facts
        user='\n\n'.join([(pre.rstrip()+'\n\n'+facts).strip(),e40.FIELD+price,e40.END])
        system,body,answer=t['messages']
        assert system['content']==e40.SYSTEM and body['content']==user
        assert answer['role']=='assistant' and v.parse(answer['content'],True)==t['probability']
        examples.append((msgs,answer['content']))
    fingerprint=codex_pairs.sha(json.dumps(examples,ensure_ascii=False))
    assert fingerprint=="fa97ca0e0f342d57a5b18924e301c6b3b866700cf56a0e1724ce6bba65a4dc08"
    print('Verified',len(examples),'training targets,',changed,'precision corrections, 350 frozen E17 cases',fingerprint,flush=True)
    return examples,rows,fingerprint

def verify(rows,ans):
    for r,t in zip(rows,ans,strict=True):
        assert r['id']==t['id'] and type(t['cutoff'])==bool and t['p']==v.parse(t['answer'],not t['cutoff'])

def generate(rows):
    import torch,transformers,peft
    tok=transformers.AutoTokenizer.from_pretrained(v.MODEL,revision=v.REV,padding_side='left')
    base=transformers.AutoModelForImageTextToText.from_pretrained(v.MODEL,revision=v.REV,dtype=torch.bfloat16)
    model=peft.PeftModel.from_pretrained(base,OUT/'adapter').to('cuda').eval()
    eos=base.generation_config.eos_token_id
    stops=set(eos if isinstance(eos,list) else [eos])
    limit=base.config.get_text_config().max_position_embeddings
    result=[]
    for i in range(0,len(rows),6):
        batch=rows[i:i+6]
        f=OUT/f'pred-{i:03}.json'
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
            verify(batch,answers)
            lock(f,answers)
        answers=json.loads(f.read_text())
        verify(batch,answers)
        result.extend(answers)
        print(len(result),'/350 saved',flush=True)
    lock(OUT/'predictions.json',result)

def score(rows,answers):
    assert digest(D/'outcomes.json')=='71d2631ffaa879c78526e6bf128a5970abd22d2e511f98d103492294ed81b0ab'
    y=json.loads((D/'outcomes.json').read_text())
    pred={'e17c':answers}
    for a,h in [('old','e973a854a64cf9eecdbedeb84e78de722c177af6859246caf86bb67f74096e17'),
                ('fresh','84fb5a9daa0ad9bfd743ef884a31117555788dad61f0b466e87d1160f74435f7')]:
        f=D/(a+'.json')
        assert digest(f)==h
        pred[a]=json.loads(f.read_text())
    for v1 in pred.values():verify(rows,v1)
    report={}
    for cohort in ('primary','overlap'):
        for route in ('all','full','removed'):
            idx=[j for j,r in enumerate(rows) if r['cohort']==cohort and route in ('all',r['route'])]
            g=[rows[j] for j in idx]
            fam,ix,n=np.unique([r['family'] for r in g],return_inverse=True,return_counts=True)
            draws=np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
            t=report[cohort+'_'+route]=dict(n=len(g),families=len(n),behavior={})
            c=np.array([r['crowd'] for r in g])
            target=np.array([y[r['id'].rsplit('@',1)[0]] for r in g])
            loss={'crowd':(target-c)**2}
            match={}
            for a,data in pred.items():
                q=[data[j] for j in idx]
                p=np.array([i['p'] if i['p'] is not None else np.nan for i in q])
                valid=np.isfinite(p)
                adj=abs(p-c)*100
                loss[a]=(np.where(valid,p,c)-target)**2
                match[a]=np.where(valid,(p==c).astype(float),np.nan)
                t['behavior'][a]=dict(parsed=int(valid.sum()),cutoffs=sum(i['cutoff'] for i in q),
                  exact=int((p==c).sum()),moves_1pp=int((adj>=1-1e-9).sum()),
                  helped=int((loss[a]<loss['crowd']).sum()),hurt=int((loss[a]>loss['crowd']).sum()),
                  mean_abs_pp=float(adj[valid].mean()) if valid.any() else None)
            for mode,w in [('family',np.ones(len(n))),('checkpoint',n)]:
                def estimate(x):
                    return (np.bincount(ix,weights=x)/n*w).sum()/w.sum()
                def interval(x):
                    totals=np.bincount(ix,weights=x)/n*w
                    return [estimate(x),*np.quantile((draws@totals)/(draws@w),[.025,.975])]
                t[mode]=dict(brier={a:estimate(x) for a,x in loss.items()},
                    gain95={a:interval(loss[a]-loss['e17c']) for a in ['crowd','old','fresh']})
                if np.isfinite(match['fresh']+match['e17c']).all():
                    t[mode]['agreement_drop_vs_fresh95']=interval(match['fresh']-match['e17c'])
    return report

def main(mode):
    if not __debug__:raise RuntimeError('Assertions required')
    examples,rows,fingerprint=prepare()
    if mode=='check':return
    from huggingface_hub import snapshot_download
    snap=Path(snapshot_download(v.MODEL,revision=v.REV,local_files_only=True))
    assert (snap/'config.json').is_file() and any(snap.glob('*.safetensors'))
    print('Offline cache found',snap)
    if mode=='preflight':return
    assert mode=='run' and os.environ.get('SLURM_JOB_ID')
    import torch,transformers,peft,gc
    assert torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name()
    OUT.mkdir(parents=True,exist_ok=True)
    guard=open(OUT/'run.lock','a')
    fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
    lock(OUT/'manifest.json',dict(train=fingerprint,teacher=fit.EXPECTED,model=v.MODEL,revision=v.REV,
          code=digest(Path(__file__)),inputs=digest(D/'blind.json.gz'),seed=42,epochs=3,batch=6,
          max_new_tokens=512,sample=False,thinking=False,torch=str(torch.__version__),
          transformers=transformers.__version__,peft=peft.__version__,gpu=torch.cuda.get_device_name()))
    fit.ROOT=OUT
    fit.fit(examples,Path(os.environ['FORECAST_SCRATCH'])/'e17c-2b-v1')
    gc.collect()
    torch.cuda.empty_cache()
    generate(rows)
    files=['manifest.json','trained.json','predictions.json','adapter/adapter_model.safetensors','adapter/adapter_config.json']
    lock(OUT/'freeze.json',{f:digest(OUT/f) for f in files})
    report=score(rows,json.loads((OUT/'predictions.json').read_text()))
    lock(OUT/'scores.json',report)
    with zipfile.ZipFile(OUT/'partial.zip','w',zipfile.ZIP_DEFLATED) as z:
        for f in files+['freeze.json','scores.json']:z.write(OUT/f,f)
    with zipfile.ZipFile(OUT/'partial.zip') as z:assert z.testzip() is None
    (OUT/'partial.zip').replace(OUT/'e17c.zip')
    print(json.dumps(report['primary_all'],indent=2),OUT/'e17c.zip')

if __name__=='__main__':main(sys.argv[1])
