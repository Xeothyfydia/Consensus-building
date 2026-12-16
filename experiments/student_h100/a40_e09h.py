"""E09H paired numerical change prompts, original 2B adapter."""
import csv, hashlib, json, re, zipfile
from decimal import Decimal
from pathlib import Path
import numpy as np
import a40_e09f as f
from a40_e09f import ADAPTER, HASHES, digest, read, v, ARCHIVE, SHA
from a40_scope import stamp

OUT = Path.home()/'forecast-results'/'a40-e09h-v1'
ARMS = ('raw','aligned','delta')
POLL = {
    'presidential': ('Lula','Flávio Bolsonaro','Renan Santos','Romeu Zema','Ronaldo Caiado'),
    'Minas Gerais': ('Cleitinho Azevedo','Gabriel Azevedo','Mateus Simões'),
    'Rio de Janeiro': ('Eduardo Paes','Douglas Ruas'),
    'Bahia': ('ACM Neto','Jerônimo Rodrigues'),
    'Ceará': ('Ciro Gomes','Elmano de Freitas'),
    'Goiás': ('Daniel Vilela','Wilder Morais','Marconi Perillo'),
}


def extract(text):
    if 'estimated market capitalizations were' in text:
        return 'estimated market cap','USD trillion','SEC shares and closes',dict(
            re.findall(r'([A-Z]+) USD ([\d.]+) trillion',text))
    m=re.search(r'(.+) real GDP growth in (Q\d 20\d\d) was ([+-]?[\d.]+)% (.+) in the dated release',text)
    if m:
        return m[1].removeprefix('- ')+' GDP '+m[4],'pp','GDP release',{m[2]:m[3]}
    if 'Bank of Japan' in text and 'overnight call-rate guideline' in text:
        return 'BoJ','pp','BoJ',{'overnight call rate':re.search(r'([\d.]+)%',text)[1]}
    if 'Swissinfo' in text and 'initiative' in text:
        return 'Swiss initiative','pp','YouGov' if 'YouGov' in text else 'Tamedia',{
            name:value for value,name in re.findall(r'([\d.]+)% (support|opposition|undecided)',text)}
    if 'runoff' in text.lower() or 'rejection' in text.lower():
        return
    if 'first-round' in text or 'gubernatorial scenario' in text or 'gubernatorial voting intention' in text:
        source=next((x for x in ['AtlasIntel','Datafolha','Genial/Quaest','Ipsos-Ipec'] if x in text),None)
        if not source:return
        for region,names in POLL.items():
            if region not in text and not (region=='presidential' and 'Lula' in text):continue
            values={}
            for name in names:
                match=re.search(re.escape(name)+r'(?: at)? ([\d.]+)%',text)
                if match:values[name]=match[1]
            if len(values)>=2:
                return region+' voting intention','pp',source,values


def latest(block, cutoff):
    records=[]
    for line in block.splitlines():
        text,sep,rest=line.partition(' (published ')
        if not sep:return
        when=rest.split(',')[0]
        if not when.endswith('Z') or stamp(when)>=cutoff:return
        records.append((when,text))
    if not records:return
    when,text=max(records)
    data=extract(text)
    if data:return (when,*data)


def compare(a,b):
    if not a or not b or a[0]>=b[0] or a[1:3]!=b[1:3]:return
    common=[k for k in a[4] if k in b[4]]
    if not common:return
    values={k:(Decimal(a[4][k]),Decimal(b[4][k])) for k in common}
    if a[1].endswith('voting intention') or a[1]=='Swiss initiative':
        first,second=common[:2]
        values[first+' minus '+second+' (pp)']=tuple(x-y for x,y in zip(values[first],values[second]))
    return [dict(series=k,previous=str(x),current=str(y),change=f'{y-x:+f}',unit=a[2]) for k,(x,y) in values.items()]


def prepare():
    raw={x['checkpoint_id']:x for x in v.load_rows(v.DATA/'inputs.jsonl.gz','validation')}
    with (v.HERE/'cpu/scope.csv').open() as stream:
        quotes={x['checkpoint']:x['quote_time'] for x in csv.DictReader(stream)}
    def point(k):
        return latest(f.e.old.facts(raw[k]),min(stamp(quotes[k]),stamp(raw[k]['as_of_utc'])))
    selected=[]
    controls={r['id']:r['variants']['C'] for r in f.e.prepare()}
    for r in f.prepare():
        if r['repeated']:continue
        a,b=point(r['previous']),point(r['id'])
        values=compare(a,b)
        if not values:continue
        r.update(values=values,sources=[a[3],b[3]],published=[a[0],b[0]],series=a[1])
        system,user=controls[r['id']]
        marker='\n\nThe crowd probability for Yes is '
        assert user['content'].count(marker)==1
        note=('Compare the previous and current figures. Treat differences as descriptive. '
              'Sources, scenarios and samples may differ. Do not count the same evidence twice.')
        variants={}
        for arm in ARMS:
            block=note
            if arm!='raw':
                block+='\n'+a[1]+' (previous to current, pp means percentage points):'
                for item in values:
                    unit='%' if item['unit']=='pp' and not item['series'].endswith('(pp)') else ''
                    block+=f"\n{item['series']}: {item['previous']}{unit} to {item['current']}{unit}"
                    if item['unit']!='pp':block+=' '+item['unit']
                    if arm=='delta':block+=f" (change {item['change']} {item['unit']})"
            text=user['content'].replace(marker,'\n\n'+block+marker)
            variants[arm]=[system,dict(user,content=text)]
        r['variants']=variants
        selected.append(r)
    assert len(selected)==82 and len({r['family'] for r in selected})==10
    return selected


def batches(rows):
    return [rows[:2]]+[rows[i:i+6] for i in range(2,len(rows),6)]


def path(n,arm):
    return OUT/f'{n:03}-student-{arm}.json'


TOTAL=246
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
    names=('crowd',*ARMS)
    families,ix,n=np.unique([r['family'] for r in rows],return_inverse=True,return_counts=True)
    losses=[]
    for r in rows:
        p=[r['crowd']]+[pred[r['id'],a] for a in ARMS]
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
        for arm in ARMS:
            file=path(n,arm)
            files.append(file)
            for x in read(file,batch):
                pred[x['id'],arm]=x['p']
    assert len(pred)==TOTAL
    labels=json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    groups={'all':rows,
            'same_source':[r for r in rows if r['sources'][0]==r['sources'][1]],
            'without_brazil':[r for r in rows if r['family']!='brazil-elections-2026'],
            'paired':[r for r in rows if all(pred[r['id'],a] is not None for a in ARMS)]}
    summary={'parsed':{a:sum(pred[r['id'],a] is not None for r in rows) for a in ARMS}}
    print('Parsed',summary['parsed'])
    for key,group in groups.items():
        if not group:continue
        s=summary[key]=score(group,pred,labels)
        print(key,s['n'],s['families'])
        for mode in ('family','checkpoint'):
            print(mode,{k:round(b,6) for k,b in s[mode]['brier'].items()})
            for name in ('delta_vs_aligned','delta_vs_raw','delta_vs_crowd','aligned_vs_raw'):
                print(name,np.round(s[mode]['gain95'][name],6))
    v.save(OUT/'scores.json',summary)
    v.save(OUT/'comparisons.json',[{k:x for k,x in r.items() if k!='variants'} for r in rows])
    tmp=OUT/'e09h.tmp'
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
        for file in files+[OUT/'scores.json',OUT/'comparisons.json']:
            z.write(file,file.name)
    tmp.replace(OUT/'e09h.zip')
    print(OUT/'e09h.zip')
