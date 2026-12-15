"""E24 exploratory paired A40 validation. Never modify source packets."""
import csv, json, hashlib, os
from datetime import datetime
from pathlib import Path
from contextlib import nullcontext
import numpy as np
import validate as v
from e19b.precision import exact
from e40 import HASHES

OUT = Path.home() / 'forecast-results' / 'a40-e24-v1'
ADAPTER = v.HERE / 'reproducibility-v1' / 'adapter'
def stamp(t):
    return datetime.fromisoformat(t.replace('Z','+00:00'))

def prepare():
    for name, digest in HASHES.items():
        assert hashlib.sha256((ADAPTER/name).read_bytes()).hexdigest()==digest
    meta=json.loads((v.DATA.parent/'multi_checkpoint_step2/platform_dates.json').read_text())
    with open(v.HERE/'cpu/scope.csv') as f:
        audit={a['checkpoint']:a for a in csv.DictReader(f)}
    cases=[]
    for raw in v.load_rows(v.DATA/'inputs.jsonl.gz','validation'):
        k=raw['checkpoint_id']
        a=audit[k]
        if a['screen'] not in ('creation_window','negative_option'):
            continue
        r=exact(raw)
        system,user=r['messages']
        q=a['question']
        assert 'Question: '+q in user['content'] and a['event']==r['event_key']
        notes={'control':''}
        if a['screen']=='creation_window':
            start=a['platform_created_at']
            assert start==meta[a['event']]['createdAt']
            assert stamp(start)<min(stamp(a['quote_time']),stamp(r['as_of_utc']))
            assert 'market creation' in user['content']
            notes['time']=f'Market creation was {start}. Earlier events are background only and cannot themselves satisfy or breach this window.'
            notes['yes']='Estimate the probability of Yes to this exact proposition: '+q
            notes['both']=notes['time']+'\n'+notes['yes']
        else:
            assert 'no one leave' in q
            notes['yes']='For this option Yes means no qualifying Cabinet departure or qualifying announcement by the deadline. A qualifying departure announcement makes this option No.'
        for arm,note in notes.items():
            text=user['content']
            if note:
                assert text.count('Timeline (oldest first):')==1
                text=text.replace('Timeline (oldest first):',note+'\n\nTimeline (oldest first):')
            cases.append(dict(id=k,event=a['event'],question=q,crowd=r['crowd_probability'],
                              screen=a['screen'],arm=arm,messages=[system,dict(user,content=text)]))
    assert len(cases)==90 and len({r['id'] for r in cases})==25 and len({r['event'] for r in cases})==5
    return cases

def run(smoke=True):
    import torch, transformers, peft
    from transformers import AutoModelForImageTextToText, AutoTokenizer
    cases=prepare()
    assert torch.cuda.is_available() and 'A40' in torch.cuda.get_device_name()
    OUT.mkdir(exist_ok=True,parents=True)
    manifest=dict(model=v.MODEL,revision=v.REV,adapter=HASHES,torch=str(torch.__version__),
                  transformers=transformers.__version__,peft=peft.__version__,
                  prompts=hashlib.sha256(json.dumps(cases,sort_keys=True).encode()).hexdigest())
    path=OUT/'manifest.json'
    if path.exists():
        assert json.loads(path.read_text())==manifest,'Run configuration changed'
    else:
        v.save(path,manifest)
    smoke_ids=[0,1,2,3]+[i for i,r in enumerate(cases) if r['screen']=='negative_option'][:2]
    order=smoke_ids+[i for i in range(len(cases)) if i not in smoke_ids]
    batches=[order[i:i+3] for i in range(0,len(order),3)]
    if not smoke:
        assert (OUT/'smoke-ok').exists(),'Run smoke first'
    tok=transformers.AutoTokenizer.from_pretrained(v.MODEL, revision=v.REV,padding_side='left')
    base=AutoModelForImageTextToText.from_pretrained(v.MODEL,revision=v.REV,dtype=torch.bfloat16)
    model=peft.PeftModel.from_pretrained(base,ADAPTER).to('cuda').eval()
    eos=base.generation_config.eos_token_id
    stops=set(eos if isinstance(eos,list) else [eos])
    for n,indices in enumerate(batches[:2] if smoke else batches):
        texts=[tok.apply_chat_template(cases[i]['messages'],tokenize=False,enable_thinking=False,
               add_generation_prompt=True) for i in indices]
        x=tok(texts,padding=True,add_special_tokens=False,return_token_type_ids=False,return_tensors='pt').to('cuda')
        for name in ('base','student'):
            path=OUT/f'{name}-{n}.json'
            if not path.exists():
                with torch.inference_mode(), (model.disable_adapter() if name=='base' else nullcontext()):
                    seq=model.generate(**x,do_sample=False,max_new_tokens=512,pad_token_id=tok.pad_token_id)
                result=[]
                for i,ids in zip(indices,seq[:,x.input_ids.shape[1]:].tolist()):
                    answer=tok.decode(ids,skip_special_tokens=True)
                    result.append(dict(index=i,id=cases[i]['id'],arm=cases[i]['arm'],answer=answer,
                                       probability=v.parse(answer,bool(stops.intersection(ids)))))
                v.save(path,result)
            data=json.loads(path.read_text())
            assert [a['index'] for a in data]==indices
            if smoke:
                print(name,[(a['arm'],a['probability']) for a in data])
                assert all(a['probability'] is not None for a in data),'Inspect smoke answers before proceeding'
        print((n+1)*6,'answers saved',flush=True)
    if smoke:
        (OUT/'smoke-ok').write_text('12 parsed')
    print('Peak allocated GiB',round(torch.cuda.max_memory_allocated()/2**30,2))

def report():
    import zipfile
    cases=prepare()
    files=[OUT/'manifest.json']
    results={}
    for name in ('base','student'):
        records={}
        for n in range(30):
            path=OUT/f'{name}-{n}.json'
            files.append(path)
            for a in json.loads(path.read_text()):
                r=cases[a['index']]
                assert (r['id'],r['arm'])==(a['id'],a['arm'])
                records[a['id'],a['arm']]=a['probability']
        assert len(records)==90
        results[name]=records
    labels=json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    summary={}
    for tag in ('creation_window','negative_option'):
        subset=[r for r in cases if r['screen']==tag]
        arms=sorted({r['arm'] for r in subset})
        checks=[r for r in subset if r['arm']=='control']
        common=[r for r in checks if all(pred[r['id'],a] is not None for pred in results.values() for a in arms)]
        print(tag,len(common),'of',len(checks),'complete across all arms')
        section=summary[tag]={'common':len(common),'total':len(checks)}
        for name,pred in results.items():
            for a in arms:
                parsed=sum(pred[r['id'],a] is not None for r in checks)
                item=section[name+'_'+a]={'parsed':parsed}
                if common:
                    for key in ('crowd','control',a):
                        item[key]=float(np.mean([((r['crowd'] if key=='crowd' else pred[r['id'],key])-labels[r['event']])**2 for r in common]))
                    item['gain_vs_control']=item['control']-item[a]
                print(name,a,item)
    v.save(OUT/'scores.json',summary)
    with zipfile.ZipFile(OUT/'e24.zip','w',zipfile.ZIP_DEFLATED) as z:
        for path in files+[OUT/'scores.json']:
            z.write(path,path.name)
    print(OUT/'e24.zip')

if __name__=='__main__':
    print(len(prepare()),'prompt variants verified')
