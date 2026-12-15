"""Run with the expanded c71f235 full/checkpoints.jsonl path."""
import gzip
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
MIX = BASE.parent/'small_model_hard_numbers/family_mix'


def rows(path):
    with (gzip.open(path, 'rt') if path.suffix == '.gz' else path.open()) as stream:
        yield from map(json.loads, stream)


def stamp(s):
    d = datetime.fromisoformat(s)
    assert d.tzinfo
    return d


def save(name, data):
    (HERE/name).write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in data))


def reconcile(path):
    canonical = {r['checkpoint_id']: r for r in rows(path) if r['split']=='train'}
    train = list(rows(HERE.parent/'train.jsonl.gz'))
    assert len(train)==len(canonical)==2071 and set(canonical)=={r['checkpoint_id'] for r in train}
    ledger = {}
    for r in train:
        k = r['checkpoint_id']
        m = canonical[k]
        assert all(m[f]==r[f] for f in ('split','event_key','crowd_probability','as_of_utc'))
        assert stamp(m['crowd_observed_at_utc']) <= stamp(r['as_of_utc'])
        ledger[k] = dict(checkpoint_id=k, event_key=r['event_key'], split='train',
                         question=m['input'].splitlines()[0].removeprefix('Question: '),
                         as_of_utc=r['as_of_utc'], crowd_observed_at_utc=m['crowd_observed_at_utc'],
                         frozen_class=r['evidence_class'], prior=[], strict_candidates=[])
    files = sorted(BASE.glob('*/*.jsonl')) + sorted((BASE/'nonpolitical_train_research').glob('*/*.jsonl'))
    files += sorted(p for p in HERE.glob('*batch*.jsonl') if int(p.stem.split('batch')[-1]) <= 55) + sorted(MIX.glob('*evidence*.jsonl')) + sorted(MIX.glob('inputs*.jsonl'))
    for p in files:
        for line,r in enumerate(rows(p),1):
            ref = f'{p.relative_to(BASE.parent)}:{line}'
            k = r.get('checkpoint_id',r.get('id'))
            if k in ledger:
                l = ledger[k]
                for f in ('crowd_observed_at_utc','as_of_utc'):
                    if r.get(f):
                        assert stamp(r[f])==stamp(l[f]),ref
                l['prior'].append([ref,r.get('status') or r.get('disposition') or r.get('reconcile_status') or 'record'])
            for i,e in enumerate(r.get('evidence',[])):
                for key in e.get('checkpoint_ids',[k]):
                    if key not in ledger:
                        continue
                    l = ledger[key]
                    if k is None:
                        l['prior'].append([ref,e['kind']])
                    if e.get('kind')!='hard_number' or not e.get('available_at_utc'):
                        continue
                    cutoff=min(stamp(l[f]) for f in ('crowd_observed_at_utc','as_of_utc'))
                    if max(stamp(e[f]) for f in ('available_at_utc','published_at_utc')) < cutoff:
                        l['strict_candidates'].append([ref,i])
    for i,e in enumerate(json.loads((HERE.parent/'publisher_evidence.json').read_text())):
        for r in train:
            if e['text'] in r['messages'][-1]['content']:
                ledger[r['checkpoint_id']]['prior'].append(['teacher_cpu_preflight/training_quality/publisher_evidence.json',i])
    events=defaultdict(Counter)
    for l in ledger.values():
        l['status']='integrated' if l['frozen_class']=='hard_numbers' else ('candidate' if l['strict_candidates'] else 'gap')
        events[l['event_key']][l['status']]+=1
    for l in ledger.values():
        l['event_counts']=events[l['event_key']]
    save('reconciliation.jsonl',ledger.values())
    print(Counter(l['status'] for l in ledger.values()),len(events),Counter((bool(c['integrated']),bool(c['candidate']),bool(c['gap'])) for c in events.values()))
    return ledger,train


if __name__=='__main__':
    reconcile(Path(sys.argv[1]))
