"""Post-E17 comparison. Full evidence primary, E09R secondary."""
import sys, json, zipfile, fcntl, tempfile
from pathlib import Path
import numpy as np

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D.parent))
from e17de import run as de
from e17b import run as b
from e17b.run import once, verify, sha, digest, v

OUT = Path.home()/'forecast-results/a40-base2b-v1'


def prepare():
    rows = de.prepare()
    assert digest(rows) == '9491410c16a25050b5a6463ac957d2fc4d91840734f6945d4c1830fd3c407bd8'
    rows = [r for r in rows if r['cohort']=='primary']
    assert len(rows)==149 and len({r['family'] for r in rows})==34
    tasks = []
    for r in rows:
        full = r['original'] if r['route']=='full' else r['other']
        assert '[No data supplied.]' not in full[1]['content']
        tasks.append(dict(id=r['id'],messages=full))
    for r in rows:
        if r['route']=='removed':
            tasks.append(dict(id=r['id'],messages=r['original']))
    assert len(tasks)==252
    assert digest(tasks)=='708309bb5ed7695934909234ee7f7d2be490a4632ac07f774104679d558b6388'
    return rows,tasks


def score(rows,arms,y):
    families,ix,n = np.unique([r['family'] for r in rows],return_inverse=True,return_counts=True)
    draws = np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
    target = np.array([y[r['id'].rsplit('@',1)[0]] for r in rows])
    assert set(target)<= {0,1}
    c = np.array([r['crowd'] for r in rows])
    loss = {'crowd':(c-target)**2}
    report = dict(n=len(rows), families=len(n), behavior={})
    for name,data in arms.items():
        verify(rows,data)
        p = np.array([i['p'] if i['p'] is not None else np.nan for i in data])
        ok = np.isfinite(p)
        loss[name] = (np.where(ok,p,c)-target)**2
        report['behavior'][name] = dict(parsed=int(ok.sum()),cutoffs=sum(i['cutoff'] for i in data),
            exact=int((c==p).sum()),helped=int((loss[name]<loss['crowd']).sum()),
            hurt=int((loss[name]>loss['crowd']).sum()))
    means = {a:np.bincount(ix,weights=x)/n for a,x in loss.items()}
    for mode,w in [('family',np.ones(len(n))),('checkpoint',n)]:
        scores = {a:float(np.average(x,weights=w)) for a,x in means.items()}
        gains = {}
        for a in arms:
            refs = ['crowd']
            if a.startswith('student'):
                refs.append(a.replace('student','base'))
            for ref in refs:
                gap = means[ref]-means[a]
                vals = (draws@(gap*w))/(draws@w)
                gains[a+'_vs_'+ref] = [float(np.average(gap,weights=w)),*np.quantile(vals,[.025,.975]).tolist()]
        report[mode] = dict(brier=scores,gain95=gains,
            reduction_vs_base_pct={k:100*(1-scores['student_'+k]/scores['base_'+k])
                if scores['base_'+k] else None for k in ('full','R')})
    return report


def run(rows,tasks,out,generate):
    files = ['manifest.json']
    arms = {}
    for name in ('base','student'):
        result = []
        for i in range(0,len(tasks),6):
            batch = tasks[i:i+6]
            f = out/f'{name}-{i:03}.json'
            if not f.exists():
                data = generate(name,batch)
                verify(batch,data)
                once(f,dict(batch=digest(batch),answers=data,checksum=digest(data)))
            saved = json.loads(f.read_text())
            data = saved['answers']
            assert saved['batch']==digest(batch) and saved['checksum']==digest(data)
            verify(batch,data)
            result.extend(data)
            print(name,len(result),'/252 saved',flush=True)
        arms[name+'_full'] = result[:149]
        replacements = {a['id']:a for a in result[149:]}
        arms[name+'_R'] = [replacements.get(a['id'],a) for a in result[:149]]
    for key,data in arms.items():
        verify(rows,data)
        once(out/(key+'.json'),data)
        files.append(key+'.json')
    once(out/'freeze.json',{f:sha(out/f) for f in files})
    labels = b.D/'outcomes.json'
    assert sha(labels)=='71d2631ffaa879c78526e6bf128a5970abd22d2e511f98d103492294ed81b0ab'
    report = score(rows,arms,json.loads(labels.read_text()))
    once(out/'scores.json',report)
    tmp = out/'partial.zip'
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
        for f in files+['freeze.json','scores.json']:
            z.write(out/f,f)
    with zipfile.ZipFile(tmp) as z:
        assert z.testzip() is None
    tmp.replace(out/'base2b.zip')
    print(json.dumps(report,indent=2),out/'base2b.zip')
    return report


def main():
    if not __debug__: raise RuntimeError('Assertions required')
    rows,tasks = prepare()
    print('149 primary cases, 34 families, 252 prompts per model.',digest(tasks))
    if '--cpu-test' in sys.argv:
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            once(out/'manifest.json',dict(synthetic=True))
            def fake(name,batch):
                return [dict(id=r['id'],answer='RATIONALE: Test.\nPROBABILITY: 0.4',p=.4,cutoff=False) for r in batch]
            a=run(rows,tasks,out,fake)
            assert a['family']['gain95']['student_full_vs_base_full']==[0,0,0]
            assert abs(a['family']['brier']['crowd']-.20433070483193277)<1e-12
            assert run(rows,tasks,out,None)==a
            print('Synthetic scoring and resume passed.')
        return
    import torch,transformers,peft
    assert torch.cuda.is_available() and 'A40' in torch.cuda.get_device_name()
    assert torch.cuda.mem_get_info()[0]>12*2**30, 'Free GPU memory first'
    manifest=dict(inputs=digest(tasks),model=v.MODEL,revision=v.REV,adapter=b.weights['old'],
        torch=str(torch.__version__),transformers=transformers.__version__,peft=peft.__version__,
        cuda=torch.version.cuda,gpu=torch.cuda.get_device_name(),batch=6,max_new_tokens=512,
        thinking=False,sample=False,dtype='bf16',code=sha(Path(__file__)),parser=sha(Path(v.__file__)))
    print('A40 and adapters verified.')
    if '--check' in sys.argv:return
    OUT.mkdir(parents=True,exist_ok=True)
    lock=open(OUT/'run.lock','a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    once(OUT/'manifest.json',manifest)
    tok=transformers.AutoTokenizer.from_pretrained(v.MODEL,revision=v.REV,padding_side='left')
    model=transformers.AutoModelForImageTextToText.from_pretrained(v.MODEL,revision=v.REV,dtype=torch.bfloat16)
    model.to('cuda').eval()
    eos=model.generation_config.eos_token_id
    stops=set(eos if isinstance(eos,list) else [eos])
    limit=model.config.get_text_config().max_position_embeddings
    loaded=False
    def generate(name,batch):
        nonlocal loaded,model
        if name=='student' and not loaded:
            model=peft.PeftModel.from_pretrained(model,b.paths['old'],adapter_name='old')
            model.to('cuda').eval()
            loaded=True
        assert loaded==(name=='student')
        if loaded: assert model.active_adapter=='old'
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
        return answers
    run(rows,tasks,OUT,generate)

if __name__=='__main__': main()
