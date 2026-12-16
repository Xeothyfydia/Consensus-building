"""Train one revised teacher adapter, compare two validation prompts."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import codex_pairs
import train
import validate as v

ROOT = v.ROOT / 'fresh-history-2b-v1'
DATA = HERE.parent / 'fresh_teacher/revised'
EXPECTED = 'f71cee7cf765b3c5d7aea2c7b4774c4d260daafac90cd5df400896748e245b48'
NOTE = ("In your rationale identify what materially changed since the earlier checkpoint "
        "before deciding whether to adjust. Give priority to updated measurements and avoid "
        "double counting. If no comparison is available, say so and evaluate the current packet alone.")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lock(path, obj):
    if path.exists():
        assert json.loads(path.read_text()) == obj, path
    else:
        v.save(path, obj)


def prepare():
    subprocess.run([sys.executable, str(DATA/'verify.py')], check=True)
    assert digest(DATA/'train.jsonl') == EXPECTED
    targets = list(map(json.loads, (DATA/'train.jsonl').read_text().splitlines()))
    rows, pairs, _ = codex_pairs.prepare()
    assert codex_pairs.sha(json.dumps(pairs, sort_keys=True)) == 'ea6d0a7e534efd348565a4cecb00af7df36099f3945158b3e37aaa8dd2984bcb'
    for key in ['family', 'checkpoint_id']:
        assert not {t[key] for t in targets}.intersection(r[key] for r in rows)
    examples = [(t['messages'][:2], t['messages'][2]['content']) for t in targets]
    previous = {}
    for r in sorted(rows, key=lambda x:x['as_of_utc']):
        k = r['checkpoint_id']
        system, body = pairs[k]['visible'].split('\n\n', 1)
        assert system == targets[0]['messages'][0]['content']
        header = 'HARD NUMBERS\n'
        facts = body.split(header)[1].split('\n\nCrowd probability')[0] if header in body else ''
        old = previous.get(r['event_key'])
        previous[r['event_key']] = (r['as_of_utc'], k, facts)
        r['prior'] = None
        other = body
        if old and facts and old[2]:
            assert old[0] < r['as_of_utc'] and 'Crowd probability for Yes:' not in old[2]
            r['prior'] = old[1]
            context = f'Earlier numerical evidence from {old[0]} for comparison only:\n{old[2]}'
            marker = '\n\nEnd your reply with exactly'
            assert body.count(marker) == body.count(header) == 1
            other = body.replace(header, context+'\n\nCurrent evidence follows.\n'+header)
            other = other.replace(marker, '\n\n'+NOTE+marker)
        r['arms'] = [[dict(role='system', content=system),dict(role='user', content=text)]
                     for text in (body, other)]
    n = sum(bool(r['prior']) for r in rows)
    assert n == 366 and len(rows) == 499 and len(examples) == 2061
    print('Verified',len(examples),'training targets,',len(rows),'validation IDs,',n,'paired histories')
    return examples, rows


def fit(examples, scratch):
    if not (ROOT/'trained.json').exists():
        work = scratch/'fresh-history-2b-v1'
        train.prepare = lambda teacher, forecasts: examples
        train.run(SimpleNamespace(teacher='fresh', forecasts=None, output=work))
        src = work/'fresh'
        assert (src/'complete').read_text().strip() == '387 steps'
        assert (src/'dataset.sha256').read_text().strip() == codex_pairs.sha(json.dumps(examples,ensure_ascii=False))
        adapter = ROOT/'adapter'
        adapter.mkdir(exist_ok=True)
        for f in (src/'adapter').iterdir():
            if f.is_file():
                dst = adapter/f.name
                if not dst.exists():
                    tmp = adapter/(f.name+'.partial')
                    shutil.copy2(f,tmp)
                    tmp.replace(dst)
                assert digest(dst) == digest(f)
        lock(ROOT/'trained.json', adapter_info())
    assert json.loads((ROOT/'trained.json').read_text()) == adapter_info()


def adapter_info():
    return {f:digest(ROOT/'adapter'/f) for f in ['adapter_model.safetensors','adapter_config.json']}


def generate(rows):
    import torch
    from peft import PeftModel
    from transformers import AutoTokenizer, AutoModelForImageTextToText
    tok = AutoTokenizer.from_pretrained(v.MODEL, revision=v.REV, padding_side='left')
    base = AutoModelForImageTextToText.from_pretrained(v.MODEL, revision=v.REV, dtype=torch.bfloat16)
    model = PeftModel.from_pretrained(base, ROOT/'adapter').to('cuda').eval()
    eos = base.generation_config.eos_token_id
    stops = set(eos if isinstance(eos,list) else [eos])
    results = []
    for arm,name in enumerate(['standard','comparison']):
        by_id = {}
        # Reuse the actual standard answer if the two prompts are identical.
        selected = [r for r in rows if not arm or r['prior']]
        for start in range(0,len(selected),16):
            batch = selected[start:start+16]
            path = ROOT/f'{name}-{start}.json'
            if not path.exists():
                texts = [tok.apply_chat_template(r['arms'][arm],tokenize=False,
                         enable_thinking=False,add_generation_prompt=True) for r in batch]
                inputs = tok(texts,padding=True,add_special_tokens=False,
                             return_token_type_ids=False,return_tensors='pt').to('cuda')
                with torch.inference_mode():
                    seq = model.generate(**inputs,do_sample=False,max_new_tokens=512,
                                         pad_token_id=tok.pad_token_id)
                records = []
                for r,ids in zip(batch,seq[:,inputs.input_ids.shape[1]:].tolist(),strict=True):
                    answer = tok.decode(ids,skip_special_tokens=True)
                    ended = bool(stops.intersection(ids))
                    records.append(dict(id=r['checkpoint_id'],answer=answer,cutoff=not ended,
                                        probability=v.parse(answer,ended)))
                v.save(path,records)
            records = json.loads(path.read_text())
            assert [x['id'] for x in records] == [r['checkpoint_id'] for r in batch]
            for x in records:
                assert x['probability']==v.parse(x['answer'],not x['cutoff'])
                by_id[x['id']]=x['probability']
            print(name,start+len(batch),'/',len(selected),'saved')
        if arm:
            for r in rows:
                if not r['prior']:
                    k=r['checkpoint_id']
                    by_id[k]=results[0][k]
        results.append(by_id)
    return results


def score(rows, predictions, labels):
    names = ['crowd','standard','comparison']
    report = {}
    for subset in ['all','history','history_without_brazil']:
        group = [r for r in rows if subset=='all' or (r['prior'] and
                 (subset=='history' or r['family']!='brazil-elections-2026'))]
        probs = np.array([[r['crowd_probability']]+[p[r['checkpoint_id']] for p in predictions]
                          for r in group],float)
        y = np.array([labels[r['event_key']] for r in group])
        assert set(y)<={0,1}
        valid = np.isfinite(probs)
        assert np.all((probs[valid]>=0)&(probs[valid]<=1))
        loss = (np.where(valid,probs,probs[:,0:1])-y[:,None])**2
        out = report[subset] = dict(n=len(group),parsed=dict(zip(names,valid.sum(0).tolist())))
        for policy,keep in [('crowd_fallback',valid[:,0]),('complete_only',valid.all(1))]:
            if not keep.any():
                continue
            fam = np.array([r['family'] for r in group])[keep]
            _,ix,n = np.unique(fam,return_inverse=True,return_counts=True)
            sums = np.zeros((len(n),3))
            np.add.at(sums,ix,loss[keep])
            w = np.random.default_rng(42).multinomial(len(n),np.full(len(n),1/len(n)),10000)
            block = out[policy] = dict(n=int(keep.sum()),families=len(n))
            for mode,x,den in [('family',sums/n[:,None],np.ones(len(n))),('checkpoint',sums,n)]:
                b = x.sum(0)/den.sum()
                boot = (w@x)/(w@den)[:,None]
                gains = {}
                for i,j in [(2,1),(2,0),(1,0)]:
                    ci = np.quantile(boot[:,j]-boot[:,i],[.025,.975])
                    gains[names[i]+'_vs_'+names[j]] = [float(b[j]-b[i]),*ci.tolist()]
                block[mode] = dict(brier=dict(zip(names,b.tolist())),gain95=gains)
    return report


def main(mode):
    if not __debug__:
        raise RuntimeError('Run without Python optimization')
    examples,rows = prepare()
    if mode=='check':
        return
    from huggingface_hub import snapshot_download
    snap = Path(snapshot_download(v.MODEL, revision=v.REV, local_files_only=True))
    assert (snap/'config.json').is_file() and any(snap.glob('*.safetensors'))
    scratch = Path(os.environ['FORECAST_SCRATCH'])
    if mode=='preflight':
        print('Offline student cache found',snap)
        return
    assert mode=='run' and os.environ.get('SLURM_JOB_ID')
    import torch
    assert torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name()
    ROOT.mkdir(exist_ok=True,parents=True)
    lock(ROOT/'manifest.json',dict(train=EXPECTED,revision=v.REV,
         prompts=codex_pairs.sha(json.dumps([(r['checkpoint_id'],r['prior'],r['arms']) for r in rows])),
         code=[digest(Path(f)) for f in [__file__,train.__file__,v.__file__]]))
    fit(examples,scratch)
    pred = generate(rows)
    v.save(ROOT/'predictions.json',dict(standard=pred[0],comparison=pred[1]))
    labels = json.loads((v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    report = score(rows,pred,labels)
    v.save(ROOT/'scores.json',report)
    print(json.dumps(report['all'],indent=2))


if __name__=='__main__':
    main(sys.argv[1])
