"""Exploratory E17B, separate from the locked H100 E17."""
import sys,os,json,gzip,hashlib,re,zipfile,fcntl
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import validate as v
OUT=Path.home()/'forecast-results/a40-e17b-v1'
paths={'old':D.parent/'reproducibility-v1/adapter','fresh':D/'fresh'}
weights={'old':'716caddb996332ce4c27a64610c808df150b0638c6495818fd5ce2f89021c1c8',
         'fresh':'eb540ed4f1ec3fe29d54b6175356bb9fcb6bb79863cc9abe381af2e1a2ab45ac'}
arms={'A':['old','original'],'B':['fresh','original'],'C':['old','standard'],'D':['fresh','standard']}
SYSTEM='You are a careful forecaster. Estimate the probability that the specified event resolves Yes using only the supplied information.'
END="""Check the resolution criteria, deadline and relevant evidence. Estimate the probability of Yes.

End your reply with exactly this format and nothing after it:
RATIONALE: <at most 80 words explaining the key evidence and uncertainties>
PROBABILITY: <your probability that the question resolves Yes, a decimal between 0 and 1>"""
def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def prepare():
    rows=json.loads(gzip.decompress((D.parent/'weekend/blind.json.gz').read_bytes()))
    assert digest(rows)=='fd766a43e48c17ec0856f5db9715495488c8367b207c006772996c240f232646'
    for r in rows:
        u=r['messages'][1]['content']
        pre,c,rest=re.split(r'\nAs of \d{4}-\d\d-\d\d, the crowd probability is (\d\.\d+)\.\n',u)
        packet,c2,_=re.split(r'The crowd probability for Yes is (\d\.\d+)\.',rest)
        assert c==c2 and float(c)==r['crowd'] and 'Optional background:\n[None]' in packet
        facts=packet.split('HARD NUMBERS\n')[1].strip().split('\n\n',1)[1].strip()
        assert (facts=='[No data supplied.]')==(r['route']=='removed')
        body=pre.rstrip()
        if r['route']=='full':
            body+='\n\nHARD NUMBERS\n'+facts
        body+='\n\nCrowd probability for Yes: '+c+'\n\n'+END
        r['original']=r.pop('messages')
        r['standard']=[dict(role='system',content=SYSTEM),dict(role='user',content=body)]
    assert len(rows)==350 and len({r['id'] for r in rows})==350
    return rows
def once(f,obj):
    if not f.exists(): v.save(f,obj)
    assert json.loads(f.read_text())==obj, f
def save_manifest(path,manifest):
    # The initial release failed on its first readback, before generating any answers.
    legacy='e377b372e9ebccb9b300c045423fe70ba8f6297975967e520b2cd74b602c60b5'
    if path.exists() and json.loads(path.read_text()).get('code')==legacy:
        prior=json.loads(path.read_text())
        assert prior==dict(manifest,code=legacy), 'Unexpected changes to legacy manifest'
        assert not any(path.parent.glob('[ABCD]*.json')), 'Existing forecasts require review'
        assert not any((path.parent/n).exists() for n in ('scores.json','freeze.json','e17b.zip'))
        once(path.with_name('manifest-before-fix.json'),prior)
        v.save(path,manifest)
    once(path,manifest)

def verify(batch,answers):
    for r,t in zip(batch,answers,strict=True):
        assert t['id']==r['id'] and type(t['cutoff'])==bool and t['p']==v.parse(t['answer'],not t['cutoff'])
def score(rows,pred,y):
    report={}
    for cohort in ('primary','overlap'):
        for route in ('all','full','removed'):
            g=[r for r in rows if r['cohort']==cohort and route in ('all',r['route'])]
            fam,ix,n=np.unique([r['family'] for r in g],return_inverse=True,return_counts=True)
            draws=np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
            t=report[cohort+'_'+route]=dict(n=len(g),families=len(n),behavior={})
            c=np.array([r['crowd'] for r in g])
            target=np.array([y[r['id'].rsplit('@',1)[0]] for r in g])
            loss={'crowd':(target-c)**2}
            match={}
            for a in arms:
                q=[pred[a][r['id']] for r in g]
                p=np.array([i['p'] if i['p'] is not None else np.nan for i in q])
                valid=np.isfinite(p)
                adj=abs(p-c)*100
                t['behavior'][a]=dict(parsed=int(valid.sum()),cutoffs=sum(i['cutoff'] for i in q),
                  exact=int((p==c).sum()),moves_1pp=int((adj>=1-1e-9).sum()),
                  mean_abs_pp=float(adj[valid].mean()) if valid.any() else None)
                match[a]=np.where(valid,(p==c).astype(float),np.nan)
                loss[a]=(np.where(valid,p,c)-target)**2
            pairs={'C_vs_A':('C','A'),'D_vs_B':('D','B'),'D_vs_C':('D','C'),'B_vs_A':('B','A')}
            def contrasts(z):
                dif={k:z[b]-z[a] for k,(a,b) in pairs.items()}
                dif['interaction']=dif['D_vs_B']-dif['C_vs_A']
                return dif
            for mode,w in [('family',np.ones(len(n))),('checkpoint',n)]:
                def estimate(x):
                    totals=np.bincount(ix,weights=x)/n*w
                    return totals.sum()/w.sum()
                def interval(x):
                    totals=np.bincount(ix,weights=x)/n*w
                    return [estimate(x),*np.quantile((draws@totals)/(draws@w),[.025,.975])]
                gains=contrasts(loss)
                gains.update({a+'_vs_crowd':loss['crowd']-loss[a] for a in arms})
                t[mode]=dict(brier={a:estimate(x) for a,x in loss.items()},gain95={a:interval(x) for a,x in gains.items()})
                if all(np.isfinite(x).all() for x in match.values()):
                    t[mode]['agreement_drop95']={a:interval(x) for a,x in contrasts(match).items()}
    return report
def check_adapters():
    for a,path in paths.items():
        assert sha(path/'adapter_model.safetensors')==weights[a],a
        assert sha(path/'adapter_config.json')=='1627e06c2ababd103d34c987601834257ba0a411c60866c6fc46d12c00633849'
def main():
    rows=prepare()
    assert digest(rows)=='0cee6bbf6b5d01e1d0f06ab6f3a0264b2d8618321fcd87e02de084cfaed063cb'
    check_adapters()
    import torch,transformers,peft
    assert 'A40' in torch.cuda.get_device_name()
    assert peft.__version__=='0.19.1'
    print('A40 verified. Both adapters verified. 350 cases, 1400 forecasts.',flush=True)
    if '--check' in sys.argv:return
    OUT.mkdir(parents=True,exist_ok=True)
    lock=open(OUT/'run.lock','a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    manifest=dict(arms=arms,model=v.MODEL,revision=v.REV,weights=weights,code=sha(Path(__file__)),parser=sha(Path(v.__file__)),
                  prompts=digest(rows),torch=str(torch.__version__),transformers=transformers.__version__,peft=peft.__version__,
                  gpu=torch.cuda.get_device_name(),cuda=torch.version.cuda,batch=6,max_new_tokens=512,thinking=False,sample=False)
    save_manifest(OUT/'manifest.json',manifest)
    model=None
    pred={}
    files=['manifest.json']
    done=0
    for a in ('A','C','B','D'):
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
                    answers.append(dict(id=r['id'],answer=answer,cutoff=not ended,p=v.parse(answer,ended)))
                verify(batch,answers)
                once(f,answers)
            answers=json.loads(f.read_text())
            verify(batch,answers)
            output.extend(answers)
            done+=len(batch)
            print(a,done,'/1400 saved',flush=True)
            if '--smoke' in sys.argv:return
        once(OUT/(a+'.json'),output)
        files.append(a+'.json')
        pred[a]={t['id']:t for t in output}
    once(OUT/'freeze.json',{n:sha(OUT/n) for n in files})
    assert sha(D/'outcomes.json')=='71d2631ffaa879c78526e6bf128a5970abd22d2e511f98d103492294ed81b0ab'
    report=score(rows,pred,json.loads((D/'outcomes.json').read_text()))
    once(OUT/'scores.json',report)
    with zipfile.ZipFile(OUT/'partial.zip','w',zipfile.ZIP_DEFLATED) as z:
        for n in files+['freeze.json','scores.json']:z.write(OUT/n,n)
    with zipfile.ZipFile(OUT/'partial.zip') as z:assert z.testzip() is None
    (OUT/'partial.zip').replace(OUT/'e17b.zip')
    print(json.dumps(report['primary_all'],indent=2),OUT/'e17b.zip')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    main()
