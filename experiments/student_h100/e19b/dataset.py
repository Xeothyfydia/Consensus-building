"""Build E19B in memory. Preserve prompts, original sequence, and all other targets."""
import csv
import hashlib
import json
import re
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import train
from precision import exact, QUOTE

def sha(data):
    return hashlib.sha256(data).hexdigest()

def fingerprint(examples):
    return sha(json.dumps(examples, ensure_ascii=False).encode())

def cohort():
    data = train.DATA/'training_quality'
    check = json.loads((data/'verification.json').read_text())
    skip = set(check['train_ids_to_exclude_for_strict_family_holdout'])
    source = data/'train.jsonl.gz'
    assert len(skip)==10 and sha(source.read_bytes())==check['input_sha256']
    kept = [r for r in train.load_rows(source,'train') if r['checkpoint_id'] not in skip]
    with (HERE.parent/'cpu/alignment_flags.csv').open() as f:
        ids = {r['checkpoint'] for r in csv.DictReader(f) if r['no_dated_observation_with_date']=='1'}
    blind = sorted((r for r in kept if r['checkpoint_id'] in ids),key=lambda x:x['as_of_utc'])
    assert len({r['checkpoint_id'] for r in kept})==len(kept)==2061
    assert len(blind)==len(ids)==172 and len({r['family'] for r in blind})==31
    return kept,blind

def blind_bytes(blind):
    return ''.join(json.dumps({k:r[k] for k in ('checkpoint_id','messages')},ensure_ascii=False)+'\n'
                   for r in blind).encode()

def dates(blind):
    quote_info = list(csv.DictReader((HERE/'dates.csv').open()))
    assert len(quote_info)==len(blind)
    for r,meta in zip(blind,quote_info,strict=True):
        assert meta['id']==r['checkpoint_id']
        when = lambda t: datetime.fromisoformat(t.replace('Z','+00:00'))
        cutoff = min(when(r['as_of_utc']),when(meta['quote_utc']))
        facts = [s for s in r['messages'][1]['content'].splitlines() if s.startswith('- ') and '(available ' in s]
        assert facts
        for fact in facts:
            time = re.search(r'\(available (?:by )?([0-9T:.-]+Z)',fact)
            assert time and when(time[1])<cutoff, (meta,fact)

def build():
    kept,blind=cohort()
    dates(blind)
    full=[exact(r) for r in kept]
    corrected=[exact(r) for r in blind]
    val=train.load_rows(train.DATA/'inputs.jsonl.gz','validation')
    assert len(val)==499 and len({r['checkpoint_id'] for r in kept+val})==2560
    validation=[exact(r) for r in val]
    assert sum(a!=b for a,b in zip(full,kept))==256
    assert sum(a!=b for a,b in zip(val,validation))==111
    assert sum(a!=b for a,b in zip(blind,corrected))==18
    blind=corrected
    source = train.HERE.parents[1]/'training_data/multi_checkpoint_teacher/train.jsonl'
    with source.open() as f:
        original={r['checkpoint_id']:r['messages'][-1]['content'] for r in map(json.loads,f)}
    path=HERE/'replacements.jsonl'
    new=list(map(json.loads,path.read_text().splitlines()))
    assert [r['checkpoint_id'] for r in new]==[r['checkpoint_id'] for r in blind]
    changes={}
    moves=modified=0
    for row,item in zip(blind,new,strict=True):
        k=item['checkpoint_id']
        assert set(item)=={'checkpoint_id','probability','rationale'}
        p=item['probability']
        why=item['rationale']
        assert type(p) in (float,int) and 0<=p<=1
        assert 1<=len(why.split())<=80 and why.strip()==why and '\n' not in why
        assert not re.search('no dated observation|PROBABILITY:|RATIONALE:|<\\|',why,re.I)
        assert 'no dated observation' in original[k]
        shown=float(QUOTE.findall(row['messages'][1]['content'])[1][1])
        old_number=original[k].rsplit('PROBABILITY:',1)[1].strip()
        assert float(old_number)==row['crowd_probability']==shown
        moves+=p!=shown
        number=old_number if p==shown else str(p)
        modified+=float(number)!=float(old_number)
        changes[k]=f'RATIONALE: {why}\nPROBABILITY: {number}'
    old=[(r['messages'],original[r['checkpoint_id']]) for r in kept]
    control=[(r['messages'],original[r['checkpoint_id']]) for r in full]
    newpairs=[(r['messages'],changes.get(r['checkpoint_id'],answer)) for r,(_,answer) in zip(full,control,strict=True)]
    assert {r['checkpoint_id'] for r,a,b in zip(full,control,newpairs,strict=True) if a!=b}==set(changes)
    report=dict(examples=len(old),unchanged_targets=len(old)-len(changes),replaced=len(changes),
                train_prompts_corrected=256,validation_prompts_corrected=111,teacher_prompts_corrected=18,
                control_sha256=fingerprint(control),validation_sha256=fingerprint(validation),
                different_from_displayed=moves,different_from_old_probability=modified,
                blind_sha256=sha(blind_bytes(blind)),baseline_sha256=fingerprint(old),
                e19b_sha256=fingerprint(newpairs),targets_sha256=sha(path.read_bytes()))
    return control,newpairs,report

if __name__=='__main__':
    _,_,report=build()
    print(json.dumps(report,indent=2))
