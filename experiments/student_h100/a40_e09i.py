"""E09I. Matched validation-only relevance control for the original 2B adapter."""
import csv, hashlib, json, re, zipfile, math
from pathlib import Path
import numpy as np
import a40_e09f as f
from a40_e09f import ADAPTER, HASHES, digest, read, v, ARCHIVE, SHA
from a40_scope import stamp

OUT = Path.home()/'forecast-results'/'a40-e09i-v1'
ARMS = ('A','B','C','D')
NOTE = ('The optional background block may repeat current evidence or concern a different '
        'event. Use only relevant evidence and do not count the same observation twice.')


def features(block):
    clean = re.sub(r'https?://\S+', '', block)
    nums = len(re.findall(r'\d+(?:[,.]\d+)*',clean))
    return len(block), nums / len(clean)


def dated(block, cutoff):
    if not block:
        return False
    for line in block.splitlines():
        pub = re.search(r'\(published (\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ),',line)
        if not pub or stamp(pub[1]) >= cutoff:
            return False
    return True


def unrelated(x,y):
    a,b=x['family'],y['family']
    if a==b or x['domain']==y['domain']:
        return False
    for theme in [('brazil',),('equity-cap','largest-company','apple','gpu-rental','openai','chatgpt','waymo'),
                  ('iran','abraham','jones-act'),('gdp','monetary','national-bank','ecb-','equity-cap','largest-company')]:
        if all(any(t in fam for t in theme) for fam in (a,b)):
            return False
    return True


def cohort():
    raw={x['checkpoint_id']:x for x in v.load_rows(v.DATA/'inputs.jsonl.gz','validation')}
    with (v.HERE/'cpu/scope.csv').open() as stream:
        quotes={x['checkpoint']:x['quote_time'] for x in csv.DictReader(stream)}
    cutoff={k:min(stamp(quotes[k]),stamp(x['as_of_utc'])) for k,x in raw.items()}
    facts={k:f.e.old.facts(x) for k,x in raw.items()}
    valid={k:features(t) for k,t in facts.items() if dated(t,cutoff[k])}
    controls={r['id']:r['variants']['control'] for r in f.e.old.prepare()}
    selected, excluded=[],{}
    for r in f.prepare():
        k,prev=r['id'],r['previous']
        if k not in valid or prev not in valid or cutoff[prev]>=cutoff[k]:
            excluded[k]='missing strict dates or non-increasing quote cutoff'
            continue
        length,density=valid[prev]
        candidates=[]
        for j,(size,rate) in valid.items():
            if not unrelated(raw[k],raw[j]) or stamp(raw[j]['as_of_utc'])>cutoff[prev]:
                continue
            if facts[j] in (facts[k],facts[prev]) or not dated(facts[j],cutoff[prev]):
                continue
            ratios=(size/length,rate/density)
            if not all(2/3<=x<=1.5 for x in ratios):
                continue
            candidates.append((sum(abs(math.log(x)) for x in ratios),digest([k,j]),j,ratios))
        if not candidates:
            excluded[k]='no eligible cross-domain match'
            continue
        _,_,j,ratios=min(candidates)
        system,user=controls[k]
        prefix,tail=user['content'].split('HARD NUMBERS\n')
        assert facts[k] in tail
        variants={}
        for arm,block in zip(ARMS,['',facts[prev],facts[j],facts[k]],strict=True):
            text=prefix+NOTE+'\n\nOptional background:\n'+(block or '[None]')+'\n\nCurrent evidence follows.\nHARD NUMBERS\n'+tail
            variants[arm]=[system,dict(user,content=text)]
        r.update(variants=variants,donor=j,donor_family=raw[j]['family'],ratios=ratios,
                 cutoffs=[cutoff[t].isoformat() for t in (prev,k,j)])
        selected.append(r)
    return selected,excluded


def prepare():
    rows,excluded=cohort()
    assert digest(rows)=='34fbcf1e8e750f63ff19c35a787fa5afd4c18af84a911716e5fddc6c84ccfe84'
    assert len(excluded)==37 and sum(not r['repeated'] for r in rows)==103
    return sorted(rows,key=lambda r:r['repeated'])


def batches(rows):
    changed, repeated=rows[:103],rows[103:]
    return [changed[:2]]+[changed[i:i+6] for i in range(2,len(changed),6)]+[
        repeated[i:i+6] for i in range(0,len(repeated),6)]


def path(n,arm):
    return OUT/f'{n:03}-student-{arm}.json'


def arms(batch):
    assert len({r['repeated'] for r in batch})==1
    return ARMS[:3] if batch[0]['repeated'] else ARMS


TOTAL=103*4+221*3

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
    names=('crowd','A','C','D','B')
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
        if r['repeated']:
            assert r['variants']['D']==r['variants']['B']
            pred[r['id'],'D']=pred[r['id'],'B']
    labels=json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    changed=[r for r in rows if not r['repeated']]
    groups={'changed':changed,
            'new_measure':[r for r in changed if r['change']=='new_measure'],
            'changed_without_brazil':[r for r in changed if r['family']!='brazil-elections-2026'],
            'paired_changed':[r for r in changed if all(pred[r['id'],a] is not None for a in ARMS)],
            'repeated':[r for r in rows if r['repeated']],
            'all':rows}
    summary={'parsed':{a:sum(pred[r['id'],a] is not None for r in rows) for a in ARMS}}
    print('Parsed',summary['parsed'])
    for key,group in groups.items():
        if not group:continue
        s=summary[key]=score(group,pred,labels)
        s['parsed']={a:sum(pred[r['id'],a] is not None for r in group) for a in ARMS}
        print(key,s['n'],s['families'])
        for mode in ('family','checkpoint'):
            print(mode,{k:round(b,6) for k,b in s[mode]['brier'].items()})
            for name in ('B_vs_C','B_vs_A','B_vs_D','B_vs_crowd','C_vs_A','D_vs_A'):
                print(name,np.round(s[mode]['gain95'][name],6))
    v.save(OUT/'scores.json',summary)
    v.save(OUT/'comparisons.json',[{k:x for k,x in r.items() if k!='variants'} for r in rows])
    v.save(OUT/'excluded.json',cohort()[1])
    tmp=OUT/'e09i.tmp'
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
        for file in files+[OUT/'scores.json',OUT/'comparisons.json',OUT/'excluded.json']:
            z.write(file,file.name)
    tmp.replace(OUT/'e09i.zip')
    print(OUT/'e09i.zip')
