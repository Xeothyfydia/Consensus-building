"""Run here with NumPy and the three commits below fetched locally. No inference."""
import base64, gzip, hashlib, io, json, subprocess, zipfile
from collections import Counter
from pathlib import Path
import numpy as np
from score_mix import aggregate, checkpoint_mix, HERE, read
import prompts

OLD = '1d169f22599b91703e194d10066446f44952a064'
NEW = 'a0862899d64fdf471249ee430c1a4621c2d58ac2'
pop = json.loads((HERE/'population.json').read_text())
DATA = pop['dataset_commit']
arms = ['with_hn','no_hn']
def blob(commit,path):
    return subprocess.check_output(['git','show',commit+':'+path],cwd=HERE)
def lines(raw):
    return [json.loads(x) for x in raw.splitlines()]
def dataset(path):
    return blob(DATA,'training_data/'+path)
def index(rows,keys):
    result={(r['id'],r['arm']):r for r in rows}
    assert len(result)==len(rows) and set(result)=={(k,a) for k in keys for a in arms}
    for (k,_),r in result.items():
        assert r['crowd']==manifest[k]['crowd_probability'] and len(r['samples'])==2
    return result

manifest={r['checkpoint_id']:r for r in read(HERE/'manifest.jsonl')}
assert len(manifest)==len({m['family'] for m in manifest.values()})==252
political=[k for k,m in manifest.items() if m['domain']=='political']
old=index(lines(blob(OLD,'experiments/small_model_hard_numbers/family_mix/outputs/Qwen3.5-9B__budget/forecasts.jsonl')),manifest)
z=zipfile.ZipFile(io.BytesIO(blob(NEW,'notebooks/political_9b_26_mixed.zip')))
backup=zipfile.ZipFile(HERE.parents[2]/'notebooks/recovery/political_9b_recovery_06_of_26.zip')
assert z.testzip() is None and backup.testzip() is None
nb=json.loads((HERE.parents[2]/'notebooks/political_9b_a40_resume.ipynb').read_text())
payload=gzip.decompress(base64.b64decode(next(l for l in nb['cells'][1]['source'] if l.startswith('payload =')).split("'")[1]))
packets={r['id']:r for r in json.loads(payload)}
original={r['id']:r for r in read(HERE/'inputs_political.jsonl')}
assert set(original)==set(political) and len(political)==90
new={}; samples={}; info=None
for batch,n in [('followup',23),('supplement',3)]:
    inputs=read(HERE/f'inputs_political_{batch}.jsonl')
    path=f'outputs_political_{batch}/Qwen3.5-9B__budget/'
    meta=json.loads(z.read(path+'run_info.json'))
    assert info is None or info==meta
    info=meta
    assert len(inputs)==n
    for r in inputs:
        k=r['id']
        assert k in political and packets[k]['batch']==batch and (k,arms[0]) not in new
        assert r['crowd_probability_yes']==packets[k]['crowd']==manifest[k]['crowd_probability']
        for a in arms:
            assert packets[k]['messages'][a]==prompts.messages(r,a)
            assert (prompts.messages(r,a)==prompts.messages(original[k],a))==(a=='no_hn')
    new.update(index(lines(z.read(path+'forecasts.jsonl')),[r['id'] for r in inputs]))
assert len(new)==52 and len(packets)==26
assert info['input_hash']==hashlib.sha256(payload).hexdigest()
assert info['revision']=='c202236235762e1c871ad0ccb60c8ee5ba337b9a' and info['budget']==4096
assert info['kaggle']==json.loads(backup.read('political_9b_t4/run_info.json'))
assert all(info[k]==v for k,v in info['kaggle'].items() if k not in ('gpu','torch'))
for (k,a),r in new.items():
    for i,s in enumerate(r['samples']):
        assert s['error'] is None and 0<=s['probability']<=1 and s['rationale'].strip()
        samples[f'{k}|{a}|{i}']=s
tags=set(info['kaggle_tags'])
assert len(tags)==24 and len({t.split('|')[0] for t in tags})==6
for t in tags:
    assert json.loads(backup.read('political_9b_t4/'+hashlib.sha256(t.encode()).hexdigest()+'.json'))==dict(tag=t,sample=samples[t])
print('verified',len(samples),Counter((t.split('|')[1],s['forced']) for t,s in samples.items()))
labels={r['event_key']:r['label'] for r in json.loads(dataset('simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json'))}
for name in ['expansion','validation_extension']:
    for k,v in json.loads(dataset('multi_checkpoint_v1/'+name+'_labels_DO_NOT_PROMPT.json')).items():
        labels[k]=float(v['outcome_prices'][v['outcomes'].index('Yes')])
population=lines(dataset('multi_checkpoint_v1/full/checkpoints.jsonl'))
names=['crowd','first','first_control','updated','updated_control']
records=[]
for k,m in manifest.items():
    c=m['crowd_probability']; y=labels[m['event_key']]
    assert y in (0,1)
    probs=[c]
    for run in [old,new if k in packets else old]:
        for a in arms:
            p,valid=aggregate(run[k,a]['samples'],c)
            assert valid==2
            probs.append(p)
    records.append(dict(id=k,family=m['family'],category=m['category'],changed=k in packets,
                        y=y,**dict(zip(names,probs))))
loss=np.array([[(r[a]-r['y'])**2 for a in names] for r in records])
published=json.loads((HERE/'scores.json').read_text())['Qwen3.5-9B__budget']
counts=pop['full_family_counts']
freq=Counter(r['category'] for r in records)
comparisons=[(0,3),(1,3),(4,3),(0,1),(2,4),(0,4)]
def report(ids,stratify=False):
    rng=np.random.default_rng(0)
    strata={}
    for i in ids:
        strata.setdefault(records[i]['category'] if stratify else 'all',[]).append(i)
    weights=[counts[g]/freq[g]*len(ii) if stratify else 1 for g,ii in strata.items()]
    point=np.average([loss[ii].mean(0) for ii in strata.values()],axis=0,weights=weights)
    draws=np.average([loss[rng.choice(ii,(4000,len(ii)))].mean(1) for ii in strata.values()],axis=0,weights=weights)
    res={'n':len(ids),'brier':dict(zip(names,point))}
    for i,j in comparisons:
        res[names[i]+'_minus_'+names[j]]=[point[i]-point[j],*np.percentile(draws[:,i]-draws[:,j],[2.5,97.5])]
    return res
changed=[i for i,r in enumerate(records) if r['changed']]
pol=[i for i,r in enumerate(records) if r['id'] in political]
out={}
for group,idx in [('changed',changed),('political',pol),('overall',list(range(252)))]:
    out[group]=report(idx)
    if group!='changed':
        res=out[group+'_category_weighted']=report(idx,True)
        assert np.allclose(list(res['brier'].values())[:3],list(published[group]['brier'].values()),atol=1e-12,rtol=0)
for prefix,cols in [('first',[0,1,2]),('updated',[0,3,4])]:
    out[prefix+'_population']=checkpoint_mix(list(manifest.values()),loss[:,cols],population)
assert np.allclose(list(out['first_population']['brier'].values()),list(published['checkpoint_weighted_overall']['brier'].values()),atol=1e-12,rtol=0)
# Sensitivity: assign each sampled family its full political checkpoint count.
mass=Counter(r['family'] for r in population if r['domain']=='political')
for group,idx in [('changed',changed),('political',pol)]:
    w=np.array([mass[records[i]['family']] for i in idx])
    assert (w>0).all()
    draws=np.random.default_rng(0).integers(len(idx),size=(4000,len(idx)))
    point=np.average(loss[idx],axis=0,weights=w)
    sims=(loss[idx][draws]*w[draws][:,:,None]).sum(1)/w[draws].sum(1)[:,None]
    result={'n':len(idx),'represented_volume':int(w.sum()),'brier':dict(zip(names,point))}
    for i,j in comparisons:
        result[names[i]+'_minus_'+names[j]]=[point[i]-point[j],*np.percentile(sims[:,i]-sims[:,j],[2.5,97.5])]
    out[group+'_volume']=result
(HERE/'political_mixed_scores.json').write_text(json.dumps(dict(summary=out,changed=[records[i] for i in changed]),indent=2)+'\n')
