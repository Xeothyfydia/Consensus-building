"""E27 prompt comparison. Frozen Codex -> 2B student only."""
import argparse
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import endpoints
import validate as v
from e40 import HASHES

OUT = v.ROOT / 'e27-2b-v1'
CONF = ("If the displayed crowd probability is below 10% or above 90%, keep it unless "
        "particularly strong, specific evidence contradicts it. Explain any departure.")
SEM = ("For elections, poll support and vote share measure the fraction of votes or respondents. "
       "Estimate the probability of the exact event in the question, such as qualifying, winning "
       "or finishing in a specified position. Do not substitute a vote share for that probability.")
ARMS = dict(control='', confidence=CONF, distinction=SEM, combined=CONF+'\n'+SEM)
MARK = 'End your reply with exactly this format and nothing after it:'
MOTIVATING = {'0x023a8c2f','0x7b22caee','0x34e779bc'}


def prompt(row, arm):
    system, user = row['messages']
    text = user['content']
    assert text.count(MARK)==1
    if ARMS[arm]:
        text = text.replace(MARK, ARMS[arm]+'\n\n'+MARK)
    return [system,dict(role='user',content=text)]


def prepare():
    rows = v.load_rows(v.DATA/'inputs.jsonl.gz','validation')
    pairs = endpoints.inputs(rows)
    assert len(rows)==len({r['checkpoint_id'] for r in rows})==499
    assert len(pairs)==84 and sum(x[2] for x in pairs)==18
    sets = dict(natural=rows,exact=[x[0] for x in pairs],near=[x[1] for x in pairs])
    digest = hashlib.sha256()
    for group in sets.values():
        for r in group:
            for arm in ARMS:
                msgs = prompt(r,arm)
                assert msgs[0]==r['messages'][0]
                text=msgs[1]['content']
                if arm!='control':
                    text=text.replace(ARMS[arm]+'\n\n','',1)
                assert text==r['messages'][1]['content']
                digest.update(json.dumps([r['checkpoint_id'],msgs]).encode())
    print('499 natural and 84 exact/near pairs verified across four prompts',digest.hexdigest())
    return sets, digest.hexdigest()


def infer(sets):
    import torch
    from peft import PeftModel
    from transformers import AutoModelForImageTextToText, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(v.MODEL, revision=v.REV, padding_side='left')
    base = AutoModelForImageTextToText.from_pretrained(v.MODEL,revision=v.REV,dtype=torch.bfloat16)
    model = PeftModel.from_pretrained(base,v.ADAPTER).to('cuda').eval()
    eos = base.generation_config.eos_token_id
    stops = set(eos if isinstance(eos,list) else [eos])
    outputs = {}
    for name, rows in sets.items():
        values = np.full((len(rows),len(ARMS)),np.nan)
        for j,arm in enumerate(ARMS):
            for i in range(0,len(rows),16):
                batch = rows[i:i+16]
                path = OUT/f'{name}-{arm}-{i}.json'
                if path.exists():
                    rec = json.loads(path.read_text())
                else:
                    prompts = [tok.apply_chat_template(prompt(r,arm),tokenize=False,
                               enable_thinking=False,add_generation_prompt=True) for r in batch]
                    x = tok(prompts,padding=True,add_special_tokens=False,
                            return_token_type_ids=False,return_tensors='pt').to('cuda')
                    with torch.inference_mode():
                        seq = model.generate(**x,do_sample=False,max_new_tokens=512,
                                             pad_token_id=tok.pad_token_id)
                    rec = []
                    for r,ids in zip(batch,seq[:,x.input_ids.shape[1]:].tolist()):
                        text = tok.decode(ids,skip_special_tokens=True)
                        ended = bool(stops.intersection(ids))
                        rec.append(dict(id=r['checkpoint_id'],answer=text,cutoff=not ended,
                                        probability=v.parse(text,ended)))
                    v.save(path,rec)
                assert [x['id'] for x in rec]==[r['checkpoint_id'] for r in batch]
                values[i:i+len(batch),j]=[x['probability'] for x in rec]
                print(name,arm,f'{i+len(batch)}/{len(rows)} saved',flush=True)
        outputs[name]=values
    return outputs


def summarize(loss, families):
    valid = np.isfinite(loss).all(axis=1)
    result = dict(n=len(loss),common=int(valid.sum()))
    if not valid.any():
        return result
    names,inv,n = np.unique(families[valid],return_inverse=True,return_counts=True)
    sums = np.zeros((len(names),loss.shape[1]))
    np.add.at(sums,inv,loss[valid])
    draws=np.random.default_rng(42).integers(len(n),size=(10000,len(n)))
    result['families']=len(n)
    for mode,x,w in [('checkpoint',sums,n),('family',sums/n[:,None],np.ones(len(n)))]:
        b=x.sum(axis=0)/w.sum()
        boot=x[draws].sum(axis=1)/w[draws].sum(axis=1)[:,None]
        table=result[mode]=dict(brier=dict(zip([*ARMS,'crowd'],b.tolist())))
        for label,k in [('control',0),('crowd',4)]:
            ci=np.quantile(boot[:,k,None]-boot[:,:4],[.025,.975],axis=0)
            table['gain_vs_'+label]=dict(zip(ARMS,np.vstack([b[k]-b[:4],ci]).T.tolist()))
    return result


def score(sets,p):
    rows=sets['natural']
    labels=json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    y=np.array([labels[r['event_key']] for r in rows])
    q=np.array([r['crowd_probability'] for r in rows])
    shown=np.array([float(re.findall(endpoints.PATTERN,r['messages'][1]['content'])[0][1]) for r in rows])
    fam=np.array([r['family'] for r in rows])
    loss=(np.column_stack([p['natural'],q])-y[:,None])**2
    report=dict(parsed={k:dict(zip(ARMS,np.isfinite(x).sum(axis=0).tolist())) for k,x in p.items()})
    for key,mask in dict(overall=np.ones(len(rows),bool),extreme=(shown<.1)|(shown>.9),
                         political=np.array([r['domain']=='political' for r in rows]),
                         nonpolitical=np.array([r['domain']=='nonpolitical' for r in rows]),
                         without_brazil=fam!='brazil-elections-2026').items():
        report[key]=summarize(loss[mask],fam[mask])
    delta=np.abs(p['exact']-p['near'])
    common=np.isfinite(delta).all(axis=1)
    upper=np.array(['The crowd probability for Yes is 1.000' in r['messages'][1]['content'] for r in sets['exact']])
    cases=np.array([r['checkpoint_id'].split(':')[1][:10] in MOTIVATING and
                    r['checkpoint_id'].endswith(('20260915','20260921')) for r in sets['exact']])
    assert cases.sum()==3 and upper.sum()==18
    for key,mask in dict(low=~upper,high=upper,motivating=cases,other_upper=upper & ~cases).items():
        d=delta[common & mask]
        report[key]=dict(n=int(mask.sum()),common=len(d),
                         jumps_50pp=dict(zip(ARMS,(d>=.5).sum(axis=0).tolist())),
                         mean_abs_pp=dict(zip(ARMS,(100*d.mean(axis=0)).tolist())) if len(d) else None)
    return report


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['check','preflight','run'])
    mode=parser.parse_args().mode
    sets,digest=prepare()
    if mode=='check':
        return
    from huggingface_hub import snapshot_download
    snapshot=Path(snapshot_download(v.MODEL,revision=v.REV,local_files_only=True))
    assert (snapshot/'config.json').is_file() and any(snapshot.glob('*.safetensors'))
    for file,h in HASHES.items():
        assert hashlib.sha256((v.ADAPTER/file).read_bytes()).hexdigest()==h,file
    print('Base snapshot found and adapter verified')
    if mode=='preflight':
        return
    OUT.mkdir(parents=True,exist_ok=True)
    manifest=dict(prompts=digest,arms=ARMS,revision=v.REV,adapter=HASHES,
                  code={f:hashlib.sha256((v.HERE/f).read_bytes()).hexdigest()
                        for f in ['e27.py','validate.py','endpoints.py','sensitivity.py','train.py']})
    path=OUT/'manifest.json'
    if path.exists():
        assert json.loads(path.read_text())==manifest
    else:
        assert not list(OUT.glob('*.json'))
        v.save(path,manifest)
    result=score(sets,infer(sets))
    v.save(OUT/'scores.json',result)
    print(json.dumps({k:result[k] for k in ['parsed','overall','high','low','motivating']},indent=2))


if __name__=='__main__':
    main()
