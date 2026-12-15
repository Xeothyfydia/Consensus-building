"""E09C. Student-only paired validation on E09 inputs."""
import csv, json, hashlib, zipfile
from pathlib import Path
import numpy as np
import a40_prompts as e09
from a40_prompts import ADAPTER, HASHES, batches, digest, read, v

OUT = Path.home()/'forecast-results'/'a40-e09c-v1'
ARMS = ('control','freshness','repeat','compare')
TOTAL = 456 * len(ARMS)


def facts(row):
    if row is None or row['evidence_class'] != 'hard_numbers':
        return ''
    block = row['messages'][1]['content'].split('HARD NUMBERS\n',1)[1]
    data = block.split('\n\nThe crowd probability for Yes is ',1)[0].split('\n\n',1)[1]
    assert all(line.startswith('- ') for line in data.splitlines())
    return data


def prepare():
    rows = e09.prepare()
    history = sorted(v.load_rows(v.DATA/'inputs.jsonl.gz','validation'),key=lambda x:x['as_of_utc'])
    last, prior = {}, {}
    for raw in history:
        event = raw['event_key']
        previous = last.get(event)
        if previous:
            assert previous['as_of_utc'] < raw['as_of_utc']
        prior[raw['checkpoint_id']] = previous
        last[event] = raw
    current = {r['checkpoint_id']:r for r in history}
    for r in rows:
        old = prior[r['id']]
        assert not old or old['event_key']==r['event']
        before, now = facts(old), facts(current[r['id']])
        assert now
        system,user = r['variants']['control']
        del r['variants']['quantity']
        r['previous'] = old['checkpoint_id'] if old else ''
        r['repeated'] = before==now
        if not old:
            status = 'No earlier checkpoint is available.'
        elif not before:
            status = 'No numerical block was supplied at the earlier checkpoint.'
        elif before==now:
            status = 'The numerical block is unchanged from the previous checkpoint.'
        else:
            status = 'The numerical block differs from the previous checkpoint. A text change alone may not be new evidence.'
        note = status + ' If the numbers are repeated, keep the current crowd probability unless a separate new fact justifies moving. Do not count repeated evidence twice.'
        marker = '\n\nEnd your reply with exactly'
        repeat = user['content'].replace(marker,'\n\n'+note+marker)
        context = ('Earlier numerical evidence from '+old['as_of_utc']+' for comparison only:\n'+before
                   if before else status)
        compare = user['content'].replace('HARD NUMBERS\n',context+'\n\nCurrent evidence follows.\nHARD NUMBERS\n',1)
        compare = compare.replace(marker,'\n\nIn your rationale identify what materially changed since the earlier checkpoint before deciding whether to adjust. Give priority to updated measurements and avoid double counting. If no comparison is available, say so and evaluate the current packet alone.'+marker)
        for arm,text in [('repeat',repeat),('compare',compare)]:
            r['variants'][arm] = [system,dict(user,content=text)]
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

def score(rows, forecasts, labels):
    names = ('crowd',)+ARMS
    losses = []
    for r in rows:
        probs = [r['crowd']]+[forecasts[r['id'],a] for a in ARMS]
        values = np.array([r['crowd'] if x is None else x for x in probs])
        losses.append((values-labels[r['event']])**2)
    fam,ix,count = np.unique([r['family'] for r in rows],return_inverse=True,return_counts=True)
    sums = np.zeros((len(fam),len(names)))
    np.add.at(sums,ix,losses)
    draws = np.random.default_rng(42).multinomial(len(fam),np.full(len(fam),1/len(fam)),10000)
    result = dict(n=len(rows),families=len(fam))
    for mode,x,w in [('checkpoint',sums,count),('family',sums/count[:,None],np.ones(len(fam)))]:
        b = x.sum(0)/w.sum()
        boot = (draws@x)/(draws@w)[:,None]
        gains = {}
        for j in range(1,len(names)):
            for k in range(j):
                gains[names[j]+'_vs_'+names[k]] = [b[k]-b[j],*np.quantile(boot[:,k]-boot[:,j],[.025,.975])]
        result[mode] = dict(brier=dict(zip(names,b)),gain95=gains)
    return result


def report():
    rows = prepare()
    files = [OUT/'manifest.json']
    manifest = json.loads(files[0].read_text())
    assert manifest['prompts']==digest(rows)
    assert manifest['code']==hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    pred = {}
    for n,batch in enumerate(batches(rows)):
        for arm in ARMS:
            file = path(n,arm)
            files.append(file)
            for x in read(file,batch):
                pred[x['id'],arm] = x['p']
    assert len(pred)==TOTAL
    tags = {x['id']:x for x in csv.DictReader((v.HERE/'cpu/fresh.csv').open())}
    for r in rows:
        tag = tags[r['id']]
        assert tag['previous']==r['previous'] and (tag['numbers']=='repeated')==r['repeated']
    labels = json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    summary = {'parsed':{a:sum(pred[r['id'],a] is not None for r in rows) for a in ARMS}}
    groups = {'all':rows,'paired':[r for r in rows if all(pred[r['id'],a] is not None for a in ARMS)],
              'without_brazil':[r for r in rows if r['family']!='brazil-elections-2026'],
              'repeated':[r for r in rows if r['repeated']],
              'new_measure':[r for r in rows if tags[r['id']]['numbers']=='new_measure'],
              'first':[r for r in rows if r['first']]}
    for key,group in groups.items():
        if group:
            summary[key] = score(group,pred,labels)
    v.save(OUT/'scores.json',summary)
    tmp = OUT/'e09c.tmp'
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED) as z:
        for f in files+[OUT/'scores.json']:
            z.write(f,f.name)
    tmp.replace(OUT/'e09c.zip')
    print(summary['parsed'],json.dumps(summary['all'],indent=2),OUT/'e09c.zip')
