"""E09M. Compare frozen E09I A to removal of its current numerical block."""
import json, hashlib, zipfile
from pathlib import Path
import numpy as np
import a40_e09i as old
from a40_e09i import ADAPTER, HASHES, batches, digest, read, v

OUT=Path.home()/'forecast-results/a40-e09m-v1'
ARCHIVE=v.HERE/'e09i/e09i.zip'
SHA='fc48c72be035666237bb4c89df7d89b08c2d2dfd48748137c28d43ae2a3ff4e6'
TOTAL=324


def prepare():
    rows=old.prepare()
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()==SHA
    with zipfile.ZipFile(ARCHIVE) as z:
        m=json.loads(z.read('manifest.json'))
        assert m['prompts']==digest(rows) and m['adapter']==HASHES
        assert m['code']==hashlib.sha256(Path(old.__file__).read_bytes()).hexdigest()
        assert (m['model'],m['revision'])==(v.MODEL,v.REV)
        for n,batch in enumerate(batches(rows)):
            records=json.loads(z.read(old.path(n,'A').name))
            assert len(records)==len(batch)
            for r,x in zip(batch,records,strict=True):
                assert r['id']==x['id'] and x['p']==v.parse(x['answer'],not x['cutoff']) and x['p'] is not None
                r['full']=x['p']
                system,user=r['variants']['A']
                head,tail=user['content'].split('HARD NUMBERS\n')
                block,end=tail.split('\n\nThe crowd probability for Yes is ')
                guide,facts=block.split('\n\n',1)
                assert all(line.startswith('- ') for line in facts.splitlines())
                assert float(end.split()[0].rstrip('.'))==r['crowd']
                text=head+'HARD NUMBERS\n'+guide+'\n\n[No data supplied.]\n\nThe crowd probability for Yes is '+end
                assert text.replace('[No data supplied.]',facts)==user['content']
                r['variants']={'removed':[system,dict(user,content=text)]}
    return rows


def path(n,arm):
    return OUT/f'{n:03}-student-{arm}.json'


def arms(batch):
    return ('removed',)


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
        for arm in arms(batch):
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
    names=('crowd','removed','full')
    families,ix,n=np.unique([r['family'] for r in rows],return_inverse=True,return_counts=True)
    losses=[]
    for r in rows:
        p=[r['crowd']]+[pred[r['id'],a] for a in names[1:]]
        losses.append([(r['crowd'] if x is None else x)-labels[r['event']] for x in p])
    sums=np.zeros((len(n),len(names)))
    np.add.at(sums,ix,np.square(losses))
    draws=np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
    result=dict(n=len(rows),families=len(n))
    for mode,x,w in [('family',sums/n[:,None],np.ones(len(n))),('checkpoint',sums,n)]:
        b=x.sum(0)/w.sum()
        boot=(draws@x)/(draws@w)[:,None]
        gain={}
        for j in range(1,len(names)):
            for k in range(j):
                gain[names[j]+'_vs_'+names[k]]=[float(b[k]-b[j]),*np.quantile(boot[:,k]-boot[:,j],[.025,.975]).tolist()]
        result[mode]=dict(brier=dict(zip(names,b.tolist())),gain95=gain)
    return result


def report():
    rows=prepare()
    files=[OUT/'manifest.json']
    meta=json.loads(files[0].read_text())
    assert meta['prompts']==digest(rows) and meta['adapter']==HASHES
    assert meta['code']==hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    pred={}
    for n,batch in enumerate(batches(rows)):
        for arm in arms(batch):
            file=path(n,arm)
            files.append(file)
            for x in read(file,batch):
                pred[x['id'],arm]=x['p']
    assert len(pred)==TOTAL
    for r in rows:
        pred[r['id'],'full']=r['full']
    labels=json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    changed=[r for r in rows if not r['repeated']]
    groups={'changed':changed,
            'new_measure':[r for r in changed if r['change']=='new_measure'],
            'changed_without_brazil':[r for r in changed if r['family']!='brazil-elections-2026'],
            'paired_changed':[r for r in changed if all(pred[r['id'],a] is not None for a in ('full','removed'))],
            'repeated':[r for r in rows if r['repeated']],
            'all':rows}
    summary={'parsed':{a:sum(pred[r['id'],a] is not None for r in rows) for a in ('full','removed')}}
    print('Parsed',summary['parsed'])
    for key,group in groups.items():
        if not group:continue
        s=summary[key]=score(group,pred,labels)
        s['parsed']={a:sum(pred[r['id'],a] is not None for r in group) for a in ('full','removed')}
        print(key,s['n'],s['families'])
        for mode in ('family','checkpoint'):
            print(mode,{k:round(b,6) for k,b in s[mode]['brier'].items()})
            for name in ('full_vs_removed','full_vs_crowd','removed_vs_crowd'):
                print(name,np.round(s[mode]['gain95'][name],6))
    v.save(OUT/'scores.json',summary)
    v.save(OUT/'comparisons.json',[{k:x for k,x in r.items() if k!='variants'} for r in rows])
    v.save(OUT/'excluded.json',old.cohort()[1])
    tmp=OUT/'e09m.tmp'
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
        for file in files+[OUT/'scores.json',OUT/'comparisons.json',OUT/'excluded.json']:
            z.write(file,file.name)
    tmp.replace(OUT/'e09m.zip')
    print(OUT/'e09m.zip')
