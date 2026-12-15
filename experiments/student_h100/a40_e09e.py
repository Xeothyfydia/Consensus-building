"""E09E factorial validation. Archived A/control and D/compare, new B and C."""
from pathlib import Path
import hashlib, json, tempfile, zipfile
import numpy as np
import a40_e09c as old
from a40_e09c import ADAPTER, HASHES, batches, digest, read, v

OUT = Path.home()/'forecast-results'/'a40-e09e-v1'
ARCHIVE = v.HERE/'e09c/e09c.zip'
SHA = 'a5988d4cb5a86353c12fc542d7afc536786b01678723e89d9b60292b6a14b0f5'
ARMS = ('B','C')
TOTAL = 912


def prepare():
    rows = old.prepare()
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()==SHA
    with zipfile.ZipFile(ARCHIVE) as z:
        meta = json.loads(z.read('manifest.json'))
    assert meta['prompts']==digest(rows)
    assert meta['code']==hashlib.sha256(Path(old.__file__).read_bytes()).hexdigest()
    assert (meta['model'],meta['revision'],meta['adapter'])==(v.MODEL,v.REV,HASHES)
    for r in rows:
        system,user = r['variants']['control']
        other,compare = r['variants']['compare']
        assert system==other
        a,d = user['content'],compare['content']
        marker = '\n\nEnd your reply with exactly'
        start = '\n\nIn your rationale identify what materially changed'
        assert d.count(start)==a.count(marker)==d.count(marker)==1
        note = d[d.index(start):d.index(marker)]
        b = a.replace(marker,note+marker)
        c = d.replace(note,'')
        prefix,suffix = a.split('HARD NUMBERS\n',1)
        assert c.startswith(prefix) and c.endswith('HARD NUMBERS\n'+suffix)
        assert c.replace(marker,note+marker)==d and b.replace(note,'')==a
        r['history'] = 'Earlier numerical evidence from ' in c
        assert r['history']==bool(r['previous'])
        r['variants'] = {'B':[system,dict(user,content=b)],'C':[system,dict(user,content=c)]}
    assert sum(r['history'] for r in rows)==361
    return rows


def path(n,arm):
    return OUT/f'{n:03}-student-{arm}.json'


def run(smoke=True):
    import torch, transformers, peft, time
    rows=prepare()
    assert torch.cuda.is_available() and 'A40' in torch.cuda.get_device_name()
    OUT.mkdir(parents=True,exist_ok=True)
    manifest=dict(prompts=digest(rows),model=v.MODEL,revision=v.REV,adapter=HASHES,
                  torch=str(torch.__version__),transformers=transformers.__version__,peft=peft.__version__,
                  code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    manifest['archive']=SHA
    with zipfile.ZipFile(ARCHIVE) as z:
        meta=json.loads(z.read('manifest.json'))
    for key in ('torch','transformers','peft'):
        assert meta[key]==manifest[key], f'Version mismatch for {key}'
    file=OUT/'manifest.json'
    if file.exists():
        assert json.loads(file.read_text())==manifest,'Configuration changed'
    else:
        v.save(file,manifest)
    if not smoke:
        assert (OUT/'smoke-ok').read_text()==digest(manifest)
    tok=transformers.AutoTokenizer.from_pretrained(v.MODEL,revision=v.REV,padding_side='left')
    base=transformers.AutoModelForImageTextToText.from_pretrained(v.MODEL,revision=v.REV,dtype=torch.bfloat16)
    model=peft.PeftModel.from_pretrained(base,ADAPTER).to('cuda').eval()
    eos=base.generation_config.eos_token_id
    stops=set(eos if isinstance(eos,list) else [eos])
    start=time.monotonic()
    saved=fresh=0
    for n,batch in enumerate(batches(rows)):
        if smoke and n: break
        for arm in ARMS:
            text=[tok.apply_chat_template(r['variants'][arm],tokenize=False,enable_thinking=False,
                                           add_generation_prompt=True) for r in batch]
            x=tok(text,padding=True,add_special_tokens=False,return_token_type_ids=False,return_tensors='pt').to('cuda')
            file=path(n,arm)
            if not file.exists():
                with torch.inference_mode():
                    seq=model.generate(**x,do_sample=False,max_new_tokens=512,pad_token_id=tok.pad_token_id)
                data=[]
                for r,ids in zip(batch,seq[:,x.input_ids.shape[1]:].tolist(),strict=True):
                    answer=tok.decode(ids,skip_special_tokens=True)
                    ended=bool(stops.intersection(ids))
                    data.append(dict(id=r['id'],answer=answer,cutoff=not ended,p=v.parse(answer,ended)))
                v.save(file,data)
                fresh+=len(data)
            data=read(file,batch)
            saved+=len(data)
            if smoke:
                print(arm,[d['p'] for d in data])
                assert all(d['p'] is not None for d in data),'Inspect failed smoke answer'
        eta=(TOTAL-saved)*(time.monotonic()-start)/max(fresh,1)/60
        print(f'{saved}/{TOTAL} saved',f'~{eta:.0f} min left' if fresh and not smoke else '',flush=True)
    if smoke:
        (OUT/'smoke-ok').write_text(digest(manifest))
    print('Peak allocated GiB',round(torch.cuda.max_memory_allocated()/2**30,2))

def score(rows,pred,labels):
    names = ['crowd','A','B','C','D']
    loss = []
    for r in rows:
        p = [r['crowd']]+[pred[r['id'],a] for a in names[1:]]
        loss.append((np.array([r['crowd'] if x is None else x for x in p])-labels[r['event']])**2)
    fam,ix,count = np.unique([r['family'] for r in rows],return_inverse=True,return_counts=True)
    sums = np.zeros((len(fam),len(names)))
    np.add.at(sums,ix,loss)
    draws = np.random.default_rng(42).multinomial(len(fam),np.full(len(fam),1/len(fam)),10000)
    result = dict(n=len(rows),families=len(fam))
    for mode,x,w in [('checkpoint',sums,count),('family',sums/count[:,None],np.ones(len(fam)))]:
        b = x.sum(0)/w.sum()
        boot = (draws@x)/(draws@w)[:,None]
        values = np.vstack([b,boot])
        _,a,bb,c,d = values.T
        effects = {'history':((a-c)+(bb-d))/2, 'instructions':((a-bb)+(c-d))/2,
                   'interaction':(bb-d)-(a-c)}
        for j in range(1,5):
            for k in range(j):
                effects[names[j]+'_vs_'+names[k]]=values[:,k]-values[:,j]
        gains = {k:[v[0],*np.quantile(v[1:],[.025,.975])] for k,v in effects.items()}
        result[mode] = dict(brier=dict(zip(names,b)),gain95=gains)
    return result


def report():
    rows=prepare()
    files=[OUT/'manifest.json']
    meta=json.loads(files[0].read_text())
    assert meta['archive']==SHA and meta['prompts']==digest(rows)
    assert meta['code']==hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    pred={}
    with zipfile.ZipFile(ARCHIVE) as z, tempfile.TemporaryDirectory() as t:
        for n,batch in enumerate(batches(rows)):
            for arm in 'ABCD':
                if arm in ARMS:
                    file=path(n,arm)
                    files.append(file)
                else:
                    file=Path(t)/old.path(n,{'A':'control','D':'compare'}[arm]).name
                    file.write_bytes(z.read(file.name))
                for x in read(file,batch):
                    pred[x['id'],arm]=x['p']
    assert len(pred)==1824
    labels=json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    summary={'parsed':{a:sum(pred[r['id'],a] is not None for r in rows) for a in 'ABCD'}}
    history=[r for r in rows if r['history']]
    for key,group in [('history',history),('all',rows),('first',[r for r in rows if not r['history']]),
                      ('history_without_brazil',[r for r in history if r['family']!='brazil-elections-2026']),
                      ('history_paired',[r for r in history if all(pred[r['id'],a] is not None for a in 'ABCD')])]:
        if group:
            summary[key]=score(group,pred,labels)
    v.save(OUT/'scores.json',summary)
    tmp=OUT/'e09e.tmp'
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
        for f in files+[OUT/'scores.json']:
            z.write(f,f.name)
    tmp.replace(OUT/'e09e.zip')
    print(summary['parsed'])
    for key in ('history','all','first','history_without_brazil'):
        for mode in ('checkpoint','family'):
            s=summary[key][mode]
            print(key,mode,s['brier'])
            for effect in ('history','instructions','interaction'):
                print(effect,np.round(s['gain95'][effect],6))
    print(OUT/'e09e.zip')
