"""E17D/E. Reuse the routed A40 original student's prediction, infer its complement."""
import sys,json,gzip,hashlib,zipfile,fcntl,time
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from e17b import run as b
from e17b.run import once,verify,sha,digest,v
OUT=v.ROOT/'a40-e17de-v1'
SOURCE=b.OUT/'e17b.zip'
def prepare():
    rows=b.prepare()
    assert digest(rows)=='0cee6bbf6b5d01e1d0f06ab6f3a0264b2d8618321fcd87e02de084cfaed063cb'
    b.check_adapters()
    extra=json.loads(gzip.decompress((D/'repeated.json.gz').read_bytes()))
    assert digest(extra)=='3b101ccb10351d469fcffe55bd686a93c0437df27c75cbb56aa4c9f96b64b68e'
    assert set(extra)=={r['id'] for r in rows if r['route']=='removed'}
    empty='[No data supplied.]'
    for r in rows:
        sysmsg,user=r['original']
        head,rest=user['content'].split('HARD NUMBERS\n')
        guide,tail=rest.split('\n\n',1)
        facts,end=tail.split('\n\nThe crowd probability for Yes is ')
        assert (facts==empty)==(r['route']=='removed')
        replacement=extra.get(r['id'],empty)
        assert replacement!=facts and (replacement==empty or replacement.startswith('- '))
        text=head+'HARD NUMBERS\n'+guide+'\n\n'+replacement+'\n\nThe crowd probability for Yes is '+end
        r['other']=[sysmsg,dict(user,content=text)]
    return rows

def source(rows,path):
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None
        frozen=json.loads(z.read('freeze.json'))
        assert set(frozen)=={'manifest.json','A.json','B.json','C.json','D.json'}
        for f,h in frozen.items():assert hashlib.sha256(z.read(f)).hexdigest()==h
        m=json.loads(z.read('manifest.json'))
        assert m['code']==sha(Path(b.__file__)) and m['parser']==sha(Path(v.__file__))
        assert m['model']==v.MODEL and m['revision']==v.REV and m['weights']==b.weights
        assert m['arms']==b.arms and 'A40' in m['gpu'] and m['batch']==6
        assert not m['sample'] and not m['thinking'] and m['max_new_tokens']==512
        assert m['prompts']==digest(b.prepare())
        for a in b.arms:verify(rows,json.loads(z.read(a+'.json')))
        assert json.loads(z.read('scores.json'))['primary_all']['n']==149
        return json.loads(z.read('A.json')),m,frozen['A.json']

def assemble(rows,original,other):
    verify(rows,original)
    verify(rows,other)
    arms={'E09R':original,'E17D':[],'E17E':[],'E09P':[]}
    for r,a,t in zip(rows,original,other,strict=True):
        full=r['route']=='full'
        arms['E17D'].append(a if full else t)
        arms['E17E'].append(t if full else a)
        arms['E09P'].append(a if full else dict(id=r['id'],p=r['crowd'],cutoff=False,policy='crowd'))
    return arms

def score(rows,arms,y):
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
            for a,data in arms.items():
                q=[data[j] for j in idx]
                p=np.array([i['p'] if i['p'] is not None else np.nan for i in q])
                valid=np.isfinite(p)
                adj=abs(p-c)*100
                loss[a]=(np.where(valid,p,c)-target)**2
                t['behavior'][a]=dict(valid=int(valid.sum()),cutoffs=sum(i['cutoff'] for i in q),
                  forced_crowd=sum('policy' in i for i in q),exact=int((p==c).sum()),moves_1pp=int((adj>=1-1e-9).sum()),
                  helped=int((loss[a]<loss['crowd']).sum()),hurt=int((loss[a]>loss['crowd']).sum()),
                  mean_abs_pp=float(adj[valid].mean()) if valid.any() else None)
            for mode,w in [('family',np.ones(len(n))),('checkpoint',n)]:
                def estimate(x):
                    return (np.bincount(ix,weights=x)/n*w).sum()/w.sum()
                def interval(x):
                    totals=np.bincount(ix,weights=x)/n*w
                    return [estimate(x),*np.quantile((draws@totals)/(draws@w),[.025,.975])]
                names=['E09R','E09P','E17D','E17E','crowd']
                t[mode]=dict(brier={a:estimate(x) for a,x in loss.items()},
                    gain95={a+'_vs_'+k:interval(loss[k]-loss[a]) for j,a in enumerate(names) for k in names[j+1:]})
    return report

def main():
    if not __debug__:raise RuntimeError('Assertions required')
    rows=prepare()
    assert digest(rows)=='9491410c16a25050b5a6463ac957d2fc4d91840734f6945d4c1830fd3c407bd8'
    print('Verified 350 paired inputs and adapter hashes.')
    if '--check' in sys.argv:return
    OUT.mkdir(parents=True,exist_ok=True)
    lock=open(OUT/'run.lock','a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    print('Waiting for completed E17B archive',SOURCE)
    while not SOURCE.is_file():time.sleep(30)
    with (b.OUT/'run.lock').open('r') as guard:
        fcntl.flock(guard,fcntl.LOCK_SH)
        original,m,origin=source(rows,SOURCE)
    print('E17B verified. Starting 206 full and 144 removed forecasts.')
    import torch,transformers,peft
    assert 'A40' in torch.cuda.get_device_name()
    for k,val in dict(torch=str(torch.__version__),transformers=transformers.__version__,peft=peft.__version__,cuda=torch.version.cuda).items():
        assert m[k]==val,(k,m[k],val)
    once(OUT/'manifest.json',dict(source=m,original_sha256=origin,code=sha(Path(__file__)),inputs=digest(rows),adapter='old'))
    model=None
    result=[]
    for i in range(0,len(rows),6):
        batch=rows[i:i+6]
        f=OUT/f'other-{i:03}.json'
        if not f.exists():
            if model is None:
                assert torch.cuda.mem_get_info()[0]>12*2**30,'Free GPU memory by shutting down unused kernels'
                tok=transformers.AutoTokenizer.from_pretrained(v.MODEL,revision=v.REV,padding_side='left')
                base=transformers.AutoModelForImageTextToText.from_pretrained(v.MODEL,revision=v.REV,dtype=torch.bfloat16)
                model=peft.PeftModel.from_pretrained(base,b.paths['old'],adapter_name='old')
                model.to('cuda').eval()
                eos=base.generation_config.eos_token_id
                stops=set(eos if isinstance(eos,list) else [eos])
                limit=base.config.get_text_config().max_position_embeddings
            model.eval()
            assert model.active_adapter=='old'
            text=[tok.apply_chat_template(r['other'],tokenize=False,enable_thinking=False,add_generation_prompt=True) for r in batch]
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
        result.extend(answers)
        print(len(result),'/350 saved',flush=True)
    arms=assemble(rows,original,result)
    files=['manifest.json']
    for a,data in arms.items():
        once(OUT/(a+'.json'),data)
        files.append(a+'.json')
    once(OUT/'freeze.json',{name:sha(OUT/name) for name in files})
    labels=b.D/'outcomes.json'
    assert sha(labels)=='71d2631ffaa879c78526e6bf128a5970abd22d2e511f98d103492294ed81b0ab'
    report=score(rows,arms,json.loads(labels.read_text()))
    once(OUT/'scores.json',report)
    with zipfile.ZipFile(OUT/'partial.zip','w',zipfile.ZIP_DEFLATED) as z:
        for name in files+['freeze.json','scores.json']:z.write(OUT/name,name)
    with zipfile.ZipFile(OUT/'partial.zip') as z:assert z.testzip() is None
    (OUT/'partial.zip').replace(OUT/'e17de.zip')
    print(json.dumps(report['primary_all'],indent=2),OUT/'e17de.zip')
if __name__=='__main__':main()
