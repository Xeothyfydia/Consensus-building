"""Outcome feedback after the original teacher answer, on training revisions only."""
import sys,json,os,shutil,zipfile
from pathlib import Path
from decimal import Decimal
from collections import Counter
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'e12'))
import probability as p
from probability import v,train,sha,fingerprint,lock
from dataset import cohort

ROOT=v.ROOT/'feedback-2b-v1'
QUESTION=('Predict whether the proposed probability will improve the Brier score relative '
          'to the supplied crowd forecast once the event resolves. Reply HELPED or HURT.')

def verdict(c,t,y):
    assert 0<=c<=1 and 0<=t<=1 and y in (0,1)
    if c==t:return None
    return 'HELPED' if (c-y)**2>(t-y)**2 else 'HURT'

def data():
    control,_,report=p.build()
    assert report==json.loads((p.paired.HERE/'verified.json').read_text())
    kept,_=cohort()
    rows=[p.exact(r) for r in v.load_rows(v.DATA/'inputs.jsonl.gz','validation')]
    assert fingerprint(rows)==report['validation_sha256']
    for field in ('event_key','family','checkpoint_id'):
        assert not {r[field] for r in kept}&{r[field] for r in rows}
    path=HERE/'train_labels_DO_NOT_PROMPT.json'
    assert sha(path.read_bytes())=='1483d8bde3aa8a8dafeae94a91d38a09937cfe720f061e8e9b646672ca6938b8'
    labels=json.loads(path.read_text())
    assert {r['event_key'] for r in kept}==set(labels)
    examples=[]
    counts=Counter()
    for r,(msgs,target) in zip(kept,control,strict=True):
        assert r['split']=='train' and msgs==p.exact(r)['messages']
        t=Decimal(target.split('PROBABILITY:')[-1].strip())
        assert v.parse(target,True)==float(t)
        label=verdict(Decimal(str(r['crowd_probability'])),t,labels[r['event_key']])
        counts[label or 'HOLD']+=1
        examples.append((msgs,target, (QUESTION,label) if label else None))
    assert counts=={'HOLD':1076,'HURT':517,'HELPED':468}
    print('Training:',len(examples),'events:',len(labels),'verdicts:',dict(counts),'validation:',len(rows))
    return examples,rows,report

def score(rows,old,new):
    result=p.paired.score(rows,old,new)
    for g in result.values():
        g['feedback_parsed']=g.pop('e19b_parsed')
        for policy in ('crowd_fallback','complete_only'):
            for metric in g.get(policy,{}).values():
                if isinstance(metric,dict):
                    scores=metric['brier']
                    scores['feedback']=scores.pop('e19b')
    return result

def main(mode):
    if not __debug__:raise RuntimeError('Assertions required')
    examples,rows,report=data()
    if mode=='test':
        assert verdict(.5,.6,1)=='HELPED' and verdict(.5,.6,0)=='HURT'
        assert verdict(.5,.4,1)=='HURT' and verdict(.5,.4,0)=='HELPED'
        assert verdict(.5,.5,0) is None
        mock={r['checkpoint_id']:r['crowd_probability'] for r in rows}
        assert score(rows,mock,mock)['all']['crowd_fallback']['family']['gain95']['precision_control']==[0,0,0]
        class MockTokenizer:
            def convert_tokens_to_ids(self,t):return 777
            def __call__(self,t,**kw):return SimpleNamespace(input_ids=list(t.encode()))
        items=[]
        for verdict_label in ('HELPED','HURT'):
            item=dict(input_ids=[1,2,777],labels=[-100,2,777])
            train.append_feedback(MockTokenizer(),item,QUESTION,verdict_label)
            assert len(item['labels'])==len(item['input_ids'])
            assert item['labels'][:3]==[-100,2,777]
            assert [t for t in item['labels'][3:] if t!=-100]==list(verdict_label.encode())+[777]
            items.append(item['input_ids'][:-(len(verdict_label)+1)])
        assert items[0]==items[1]
        print('CPU checks passed.')
        return
    scratch=Path(os.environ['FORECAST_SCRATCH'])/'feedback-2b-v1'
    out=scratch/'feedback'
    manifest=dict(training=fingerprint(examples),validation=fingerprint(rows),revision=train.REV,
                  code=[sha(Path(f).read_bytes()) for f in (__file__,train.__file__,v.__file__,p.paired.__file__)])
    ROOT.mkdir(parents=True,exist_ok=True)
    lock(ROOT/'manifest.json',manifest)
    if mode=='preflight':
        from huggingface_hub import snapshot_download
        snap=Path(snapshot_download(v.MODEL,revision=v.REV,local_files_only=True))
        assert (snap/'config.json').is_file() and any(snap.glob('*.safetensors'))
        for f in snap.glob('*.safetensors.index.json'):
            assert all((snap/x).is_file() for x in set(json.loads(f.read_text())['weight_map'].values()))
        from transformers import AutoTokenizer
        tok=AutoTokenizer.from_pretrained(snap,local_files_only=True)
        eos=tok.convert_tokens_to_ids('<|im_end|>')
        assert eos is not None and eos!=tok.unk_token_id
        for verdict_label in ('HELPED','HURT'):
            item=dict(input_ids=[eos],labels=[eos])
            train.append_feedback(tok,item,QUESTION,verdict_label)
            assert tok.decode([i for i in item['labels'][1:] if i!=-100],skip_special_tokens=True)==verdict_label
        p.baseline(rows,report)
        print('Offline cache and E19B full-precision control verified.')
    elif mode=='train':
        train.run(SimpleNamespace(teacher='feedback',output=scratch),examples=examples)
        assert (out/'complete').read_text().strip()=='387 steps'
        assert (out/'dataset.sha256').read_text().strip()==manifest['training']
        folder=ROOT/'adapter'
        folder.mkdir(exist_ok=True)
        for src in (out/'adapter').iterdir():
            if not src.is_file():continue
            dst=folder/src.name
            if not dst.exists():
                tmp=dst.with_suffix(dst.suffix+'.tmp')
                shutil.copy2(src,tmp)
                tmp.replace(dst)
            assert sha(dst.read_bytes())==sha(src.read_bytes())
        lock(ROOT/'trained.json',dict(steps=387,adapter=sha((folder/'adapter_model.safetensors').read_bytes())))
    elif mode=='evaluate':
        folder=ROOT/'adapter'
        saved=json.loads((ROOT/'trained.json').read_text())
        assert saved['adapter']==sha((folder/'adapter_model.safetensors').read_bytes())
        val=ROOT/'validation'
        val.mkdir(exist_ok=True)
        lock(val/'manifest.json',dict(**saved,**manifest))
        records=[r for a,r in v.generate(rows,adapter=folder,out=val) if a=='student']
        new={r['id']:r['probability'] for r in records}
        assert len(new)==len(records)==499
        lock(ROOT/'predictions.json',new)
        old=p.baseline(rows,report)
        result=score(rows,old,new)
        result['cutoffs']=sum(r['cutoff'] for r in records)
        lock(ROOT/'scores.json',result)
        with zipfile.ZipFile(ROOT/'partial.zip','w',zipfile.ZIP_DEFLATED) as z:
            for f in [*ROOT.glob('*.json'),*val.glob('*.json')]:z.write(f,f.relative_to(ROOT))
        (ROOT/'partial.zip').replace(ROOT/'feedback.zip')
        print(json.dumps(result['all'],indent=2),ROOT/'feedback.zip')
    else:raise ValueError(mode)
if __name__=='__main__':main(sys.argv[1])
