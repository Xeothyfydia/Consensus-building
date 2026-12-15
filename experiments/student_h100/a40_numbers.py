"""E22 validation-only numerical placebo. Full precision in all three arms."""
from a40_scope import ADAPTER, HASHES, exact, v
from pathlib import Path
from contextlib import nullcontext
import hashlib, json, re, zipfile
import numpy as np
OUT=Path.home()/'forecast-results'/'a40-e22-v1'
ARMS=('full','masked','removed')
MODELS=('base','student')
def prepare():
    for name,digest in HASHES.items():
        assert hashlib.sha256((ADAPTER/name).read_bytes()).hexdigest()==digest
    masks=json.loads((v.HERE/'e22/masks.json').read_text())
    rows=[]
    used=set()
    for raw in v.load_rows(v.DATA/'inputs.jsonl.gz','validation'):
        if raw['evidence_class']!='hard_numbers':
            continue
        r=exact(raw)
        system,user=r['messages']
        pre,rest=user['content'].split('HARD NUMBERS\n')
        data,end=rest.split('\n\nThe crowd probability for Yes is ')
        guide,facts=data.split('\n\n',1)
        lines=[]
        overlap=False
        timeline=pre.split('Timeline (oldest first):')[-1].split('\nAs of ')[0]
        for line in facts.split('\n'):
            key,sep,src=line.partition(' (published')
            masked=masks.get(key,key)
            if masked!=key:
                used.add(key)
                pattern='(.+?)'.join(map(re.escape,masked.split('[MASK]')))
                changes=re.fullmatch(pattern,key).groups()
                for value in changes:
                    assert len(value)<15 and not re.fullmatch(r'20\d\d',value)
                    if re.search(r'(?<!\w)'+re.escape(value.lstrip('+'))+r'(?!\w)',timeline,re.I):
                        overlap=True
            lines.append(masked+sep+src)
        if '\n'.join(lines)==facts:
            continue
        def prompt(block):
            return [system,dict(user,content=pre+'HARD NUMBERS\n'+guide+'\n\n'+block+
                                '\n\nThe crowd probability for Yes is '+end)]
        variants=dict(full=prompt(facts),masked=prompt('\n'.join(lines)),removed=prompt('[No data supplied.]'))
        assert variants['full']==r['messages']
        rows.append(dict(id=r['checkpoint_id'],event=r['event_key'],family=r['family'],domain=r['domain'],
                         crowd=r['crowd_probability'],overlap=overlap,variants=variants))
    assert used==set(masks)
    return sorted(rows,key=lambda r:hashlib.sha256(r['id'].encode()).hexdigest())

if __name__=='__main__':
    rows=prepare()
    print(len(rows),len(set(r['family'] for r in rows)),sum(r['overlap'] for r in rows),[r['domain'] for r in rows[:5]])

def batches(rows):
    assert len(rows)==456
    return [rows[:2]]+[rows[i:i+6] for i in range(2,len(rows),6)]

def path(n,model,arm):
    return OUT/f'{n:03}-{model}-{arm}.json'

def read(file,batch):
    data=json.loads(file.read_text())
    assert [x['id'] for x in data]==[x['id'] for x in batch]
    assert all(v.parse(x['answer'],not x['cutoff'])==x['p'] for x in data)
    return data

def digest(rows):
    return hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()

def run(smoke=True):
    import torch, transformers, peft, time
    rows=prepare()
    assert torch.cuda.is_available() and 'A40' in torch.cuda.get_device_name()
    OUT.mkdir(parents=True,exist_ok=True)
    manifest=dict(prompts=digest(rows),model=v.MODEL,revision=v.REV,adapter=HASHES,
                  torch=str(torch.__version__),transformers=transformers.__version__,peft=peft.__version__,
                  code=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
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
            for name in MODELS:
                file=path(n,name,arm)
                if not file.exists():
                    with torch.inference_mode(), (model.disable_adapter() if name=='base' else nullcontext()):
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
                    print(name,arm,[d['p'] for d in data])
                    assert all(d['p'] is not None for d in data),'Inspect failed smoke answer'
        eta=(len(rows)*6-saved)*(time.monotonic()-start)/max(fresh,1)/60
        print(f'{saved}/{len(rows)*6} saved',f'~{eta:.0f} min left' if fresh and not smoke else '',flush=True)
    if smoke:
        (OUT/'smoke-ok').write_text(digest(manifest))
    print('Peak allocated GiB',round(torch.cuda.max_memory_allocated()/2**30,2))

def metrics(rows,pred,labels):
    if not rows: return {}
    names=['crowd']+[m+'_'+a for m in MODELS for a in ARMS]
    p=np.array([[r['crowd']]+[pred[r['id'],m,a] for m in MODELS for a in ARMS] for r in rows])
    y=np.array([labels[r['event']] for r in rows])
    fam,ix,count=np.unique([r['family'] for r in rows],return_inverse=True,return_counts=True)
    loss=(p-y[:,None])**2
    report=dict(n=len(rows),families=len(fam))
    extra=[]
    for j,m in [(1,'base'),(4,'student')]:
        for k,a in [(j+1,'masked'),(j+2,'removed')]:
            diff=np.abs(p[:,k]-p[:,j])
            extra.extend([100*diff,(diff>1e-9).astype(float)])
            names.extend([m+'_abs_pp_vs_'+a,m+'_changed_fraction_vs_'+a])
    values=np.column_stack([loss]+extra)
    sums=np.zeros((len(fam),len(names)))
    np.add.at(sums,ix,values)
    draws=np.random.default_rng(42).multinomial(len(fam),np.full(len(fam),1/len(fam)),10000)
    for mode,x,w in [('checkpoint',sums,count),('family',sums/count[:,None],np.ones(len(fam)))]:
        b=x.sum(0)/w.sum()
        boot=(draws@x)/(draws@w)[:,None]
        z=report[mode]=dict(brier=dict(zip(names[:7],b[:7])),movement=dict(zip(names[7:],b[7:])),gain95={})
        def contrasts(a):
            return {'student_full_vs_masked':a[...,5]-a[...,4], 'base_full_vs_masked':a[...,2]-a[...,1],
                    'student_minus_base_effect':(a[...,5]-a[...,4])-(a[...,2]-a[...,1]),
                    'student_full_vs_crowd':a[...,0]-a[...,4],'base_full_vs_crowd':a[...,0]-a[...,1],
                    'student_full_vs_removed':a[...,6]-a[...,4],'base_full_vs_removed':a[...,3]-a[...,1],
                    'student_masked_vs_removed':a[...,6]-a[...,5],'base_masked_vs_removed':a[...,3]-a[...,2]}
        samples=contrasts(boot)
        for key,value in contrasts(b).items():
            z['gain95'][key]=[value,*np.quantile(samples[key],[.025,.975])] if len(fam)>1 else [value,None,None]
    return report

def report():
    rows=prepare()
    files=[OUT/'manifest.json']
    assert json.loads(files[0].read_text())['prompts']==digest(rows)
    pred={}
    for n,batch in enumerate(batches(rows)):
        for m in MODELS:
            for a in ARMS:
                file=path(n,m,a)
                files.append(file)
                for x in read(file,batch):
                    pred[x['id'],m,a]=x['p']
    assert len(pred)==2736
    labels=json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    common=[r for r in rows if all(pred[r['id'],m,a] is not None for m in MODELS for a in ARMS)]
    summary={'parsed':{m+'_'+a:sum(pred[r['id'],m,a] is not None for r in rows) for m in MODELS for a in ARMS}}
    for key,group in [('all',common),('without_brazil',[r for r in common if r['family']!='brazil-elections-2026']),
                      ('no_literal_overlap',[r for r in common if not r['overlap']]),
                      *[(d,[r for r in common if r['domain']==d]) for d in ['political','nonpolitical']]]:
        summary[key]=metrics(group,pred,labels)
    v.save(OUT/'scores.json',summary)
    with zipfile.ZipFile(OUT/'e22.zip','w',zipfile.ZIP_DEFLATED) as z:
        for file in files+[OUT/'scores.json']:
            z.write(file,file.name)
    print(summary['parsed'],json.dumps(summary['all'],indent=2),OUT/'e22.zip')
