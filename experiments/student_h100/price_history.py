"""Exploratory A40 validation. Both histories vs archived E09R and a numbers-only history."""
import fcntl, hashlib, json, sys, time, zipfile
from pathlib import Path
import numpy as np
import a40_e09m as m
from a40_e09c import facts
from a40_e09m import v, digest, batches, read

OUT = Path.home()/'forecast-results/a40-price-history-v1'
ARMS = ('measurements', 'both')
ARCHIVE = v.HERE/'e09m/e09m.zip'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare():
    assert sha(ARCHIVE)=='fe99dbac5119de993cd2d3018e0141aafd3fc6dc8062fa3cce0045baa4fe0037'
    assert all(sha(m.ADAPTER/key)==val for key,val in m.HASHES.items())
    rows=m.prepare()
    source={x['checkpoint_id']:x for x in v.load_rows(v.DATA/'inputs.jsonl.gz','validation')}
    prior,last={},{}
    for k in sorted(source,key=lambda k:source[k]['as_of_utc']):
        event=source[k]['event_key']
        prior[k]=last.get(event)
        last[event]=k
    with zipfile.ZipFile(ARCHIVE) as z:
        meta=json.loads(z.read('manifest.json'))
        assert meta['prompts']==digest(rows) and meta['adapter']==m.HASHES
        assert meta['archive']==m.SHA and meta['code']==sha(Path(m.__file__))
        for n,batch in enumerate(batches(rows)):
            removed=json.loads(z.read(m.path(n,'removed').name))
            for r,x in zip(batch,removed,strict=True):
                k,p=r['id'],r['previous']
                assert k==x['id'] and x['p']==v.parse(x['answer'],not x['cutoff']) and x['p'] is not None
                r['E09R']=x['p'] if r['repeated'] else r['full']
                assert p==prior[k] and source[p]['as_of_utc']<source[k]['as_of_utc']
                old,now=(facts(source[i]) for i in (p,k))
                assert old and now and (old==now)==r['repeated']
                prev=source[p]['crowd_probability']
                assert 0<=prev<=1 and source[k]['crowd_probability']==r['crowd']
                r['prior_price']=prev
                system,user=r['variants'].pop('removed')
                prefix,tail=user['content'].split(m.old.NOTE)
                _,current=tail.split('Current evidence follows.\n')
                assert current.count('[No data supplied.]')==1
                current=current.replace('[No data supplied.]',now)
                then,today=(source[i]['as_of_utc'][:10] for i in (p,k))
                for arm in ARMS:
                    price=f'Previous crowd probability for Yes: {prev}\n' if arm=='both' else ''
                    prompt=(prefix+f'Previous checkpoint ({then})\n'+price+'Previous hard numbers:\n'+old+
                            f'\n\nCurrent checkpoint ({today})\n'+current)
                    r['variants'][arm]=[system,dict(user,content=prompt)]
    assert len(rows)==len({r['id'] for r in rows})==324
    assert len({r['family'] for r in rows})==30 and sum(r['repeated'] for r in rows)==221
    return rows,meta


def score(rows):
    labels=json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    names=['crowd','full','E09R',*ARMS]
    results={}
    for key,g in [('all',rows),('changed',[r for r in rows if not r['repeated']]),
                  ('repeated',[r for r in rows if r['repeated']]),
                  ('without_brazil',[r for r in rows if r['family']!='brazil-elections-2026']),
                  ('complete',[r for r in rows if all(r[a] is not None for a in ARMS)])]:
        if not g:
            continue
        _,ix,n=np.unique([r['family'] for r in g],return_inverse=True,return_counts=True)
        losses=np.array([[((r[k] if r[k] is not None else r['crowd'])-labels[r['event']])**2
                          for k in names] for r in g])
        sums=np.zeros((len(n),len(names)))
        np.add.at(sums,ix,losses)
        draws=np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
        s=results[key]=dict(n=len(g),families=len(n),parsed={a:sum(r[a] is not None for r in g) for a in ARMS})
        for mode,x,w in [('family',sums/n[:,None],np.ones(len(n))),('checkpoint',sums,n)]:
            b=x.sum(0)/w.sum()
            boot=(draws@x)/(draws@w)[:,None]
            gains={}
            for i,k in enumerate(names):
                for j,other in enumerate(names[:i]):
                    gains[k+'_vs_'+other]=[float(b[j]-b[i]),*np.quantile(boot[:,j]-boot[:,i],[.025,.975]).tolist()]
            s[mode]=dict(brier=dict(zip(names,b.tolist())),gain95=gains)
    ref=json.loads((v.HERE/'e09r/scores.json').read_text())
    for mode in ('family','checkpoint'):
        for k in names[:3]:
            assert abs(results['all'][mode]['brier'][k]-ref['all'][mode]['brier'][k])<1e-12
    return results


def run(rows,meta):
    import torch, transformers, peft
    assert torch.cuda.is_available() and 'A40' in torch.cuda.get_device_name()
    versions=dict(torch=str(torch.__version__),transformers=transformers.__version__,peft=peft.__version__)
    assert all(meta[k]==val for k,val in versions.items()),versions
    manifest=dict(model=v.MODEL,revision=v.REV,adapter=m.HASHES,code=sha(Path(__file__)),
                  prompts=digest(rows),archives=[m.SHA,sha(ARCHIVE)],**versions)
    file=OUT/'manifest.json'
    if file.exists():
        assert json.loads(file.read_text())==manifest,'Resume mismatch'
    else:
        v.save(file,manifest)
    tok=transformers.AutoTokenizer.from_pretrained(v.MODEL,revision=v.REV,padding_side='left')
    base=transformers.AutoModelForImageTextToText.from_pretrained(v.MODEL,revision=v.REV,dtype=torch.bfloat16)
    model=peft.PeftModel.from_pretrained(base,m.ADAPTER).to('cuda').eval()
    eos=base.generation_config.eos_token_id
    stops=set(eos if isinstance(eos,list) else [eos])
    limit=base.config.get_text_config().max_position_embeddings
    files=[file]
    start=time.monotonic()
    saved=fresh=0
    for n,batch in enumerate(batches(rows)):
        for arm in ARMS:
            file=OUT/f'{n:03}-{arm}.json'
            if not file.exists():
                text=[tok.apply_chat_template(r['variants'][arm],tokenize=False,enable_thinking=False,
                                              add_generation_prompt=True) for r in batch]
                x=tok(text,padding=True,truncation=False,add_special_tokens=False,return_token_type_ids=False,return_tensors='pt').to('cuda')
                assert x.input_ids.shape[1]+512<=limit
                with torch.inference_mode():
                    seq=model.generate(**x,do_sample=False,max_new_tokens=512,pad_token_id=tok.pad_token_id)
                records=[]
                for r,ids in zip(batch,seq[:,x.input_ids.shape[1]:].tolist(),strict=True):
                    answer=tok.decode(ids,skip_special_tokens=True)
                    ended=bool(stops.intersection(ids))
                    records.append(dict(id=r['id'],answer=answer,cutoff=not ended,p=v.parse(answer,ended)))
                v.save(file,records)
                fresh+=len(batch)
            data=read(file,batch)
            for r,x in zip(batch,data,strict=True):
                r[arm]=x['p']
            files.append(file)
            saved+=len(batch)
            eta=round((648-saved)*(time.monotonic()-start)/fresh/60) if fresh else '?'
            print(arm,saved,'/648 saved, minutes remaining ~',eta,flush=True)
    assert saved==648
    v.save(OUT/'scores.json',score(rows))
    v.save(OUT/'cases.json',rows)
    dest=OUT/'price-history.zip'
    with zipfile.ZipFile(dest.with_suffix('.tmp'),'w',zipfile.ZIP_DEFLATED) as z:
        for f in files+[OUT/'scores.json',OUT/'cases.json',Path(__file__)]:
            z.write(f,f.name)
    dest.with_suffix('.tmp').replace(dest)
    print(json.loads((OUT/'scores.json').read_text())['all'],dest)


if __name__=='__main__':
    assert __debug__
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        rows,meta=prepare()
        print('Verified 324 validation checkpoints, 30 families, 648 forecasts.',flush=True)
        if sys.argv[1:]==['--check']:
            for r in rows:
                r['both']=r['measurements']=r['E09R']
            s=score(rows)
            assert s['all']['family']['gain95']['both_vs_E09R']==[0.,0.,0.]
            print('CPU control passed',s['all']['family']['brier']['E09R'])
        elif len(sys.argv)==1:
            run(rows,meta)
        else:
            raise SystemExit('Use --check or no arguments')
