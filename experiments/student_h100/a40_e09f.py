"""E09F temporal controls. Reuse E09C control and E09E history only."""
import csv, hashlib, json, tempfile, zipfile
from pathlib import Path
import numpy as np
import a40_e09e as e
from a40_e09e import ADAPTER, HASHES, digest, read, v

OUT = Path.home()/'forecast-results'/'a40-e09f-v1'
ARCHIVE = v.HERE/'e09e/e09e.zip'
SHA = 'c7bfd61b1393a596f52662bfcfa910166ef8b958772cc57d48e99495308128fd'
ARMS = ('B','C')
TOTAL = 722


def archived(rows):
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == SHA
    predictions = {}
    with zipfile.ZipFile(ARCHIVE) as z, zipfile.ZipFile(e.ARCHIVE) as old, tempfile.TemporaryDirectory() as t:
        meta = json.loads(z.read('manifest.json'))
        assert meta['archive']==e.SHA and meta['prompts']==digest(rows)
        assert meta['code']==hashlib.sha256(Path(e.__file__).read_bytes()).hexdigest()
        assert (meta['model'],meta['revision'],meta['adapter'])==(v.MODEL,v.REV,HASHES)
        for i,batch in enumerate(e.batches(rows)):
            for arm,src,file in [('A',old,e.old.path(i,'control')),('D',z,e.path(i,'C'))]:
                local = Path(t)/file.name
                local.write_bytes(src.read(file.name))
                for x in read(local,batch):
                    assert x['p'] is not None
                    predictions[x['id'],arm] = x['p']
    assert len(predictions)==912
    return predictions


def prepare():
    rows = e.prepare()
    archived(rows)
    current = {x['checkpoint_id']:x for x in v.load_rows(v.DATA/'inputs.jsonl.gz','validation')}
    with (v.HERE/'cpu/fresh.csv').open() as f:
        tags = {x['id']:x for x in csv.DictReader(f)}
    selected = []
    for r in rows:
        if not r['history']:
            continue
        tag = tags[r['id']]
        assert tag['previous']==r['previous'] and (tag['numbers']=='repeated')==r['repeated']
        r['change'] = tag['numbers']
        system,user = r['variants']['C']
        pre,tail = user['content'].split('Earlier numerical evidence from ')
        prior,suffix = tail.split('\n\nCurrent evidence follows.\n')
        now = e.old.facts(current[r['id']])
        assert prior.endswith('\n'+e.old.facts(current[r['previous']])) and now in suffix
        contexts = {'B':'Numerical evidence section.',
                    'C':'Repeated copy of current numerical evidence, not an earlier observation:\n'+now}
        r['variants'] = {arm:[system,dict(user,content=pre+text+'\n\nCurrent evidence follows.\n'+suffix)]
                         for arm,text in contexts.items()}
        selected.append(r)
    assert len(selected)==361 and sum(r['repeated'] for r in selected)==227
    return selected


def batches(rows):
    return [rows[:2]]+[rows[i:i+6] for i in range(2,len(rows),6)]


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

def report():
    rows = prepare()
    files = [OUT/'manifest.json']
    meta = json.loads(files[0].read_text())
    assert meta['archive']==SHA and meta['prompts']==digest(rows)
    assert meta['code']==hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    pred = archived(e.prepare())
    for i,batch in enumerate(batches(rows)):
        for arm in ARMS:
            file = path(i,arm)
            files.append(file)
            for x in read(file,batch):
                pred[x['id'],arm]=x['p']
    labels = json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    parsed = {a:sum(pred[r['id'],a] is not None for r in rows) for a in 'ABCD'}
    print('Parsed',parsed)
    summary = dict(parsed=parsed)
    groups = {'all':rows, 'changed':[r for r in rows if not r['repeated']],
              'new_measure':[r for r in rows if r['change']=='new_measure'],
              'repeated':[r for r in rows if r['repeated']],
              'without_brazil':[r for r in rows if r['family']!='brazil-elections-2026'],
              'paired':[r for r in rows if all(pred[r['id'],a] is not None for a in 'ABCD')]}
    for key,group in groups.items():
        if not group:
            continue
        s = summary[key] = e.score(group,pred,labels)
        print(key,s['n'],s['families'])
        for mode in ('family','checkpoint'):
            m = s[mode]
            # The E09E factorial contrasts do not apply here.
            for name in ('history','instructions','interaction'):
                del m['gain95'][name]
            print(mode,{k:round(float(x),6) for k,x in m['brier'].items()})
            for name in ('D_vs_C','C_vs_B','B_vs_A','D_vs_crowd'):
                print(name,np.round(m['gain95'][name],6))
    v.save(OUT/'scores.json',summary)
    tmp = OUT/'e09f.tmp'
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
        for f in files+[OUT/'scores.json']:
            z.write(f,f.name)
    tmp.replace(OUT/'e09f.zip')
    print(OUT/'e09f.zip')
