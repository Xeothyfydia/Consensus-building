"""Run from fresh_teacher after build.py. No scoring or changes to targets."""
import hashlib, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path.cwd().parent))
from cpu.calibration import training


def read(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines()]


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


rows = read('train.jsonl')
original = training()
ids = [r['checkpoint_id'] for r in rows]
assert ids == [r['checkpoint_id'] for r in original]
assert len(set(ids)) == len(rows) == 2061
by_id = dict(zip(ids, rows))
prompts, answers, reasons = {}, {}, {}
flags = defaultdict(list)
for r, source in zip(rows, original):
    k = r['checkpoint_id']
    assert r['split'] == 'train' and r['family'] == source['family']
    assert [m['role'] for m in r['messages']] == ['system','user','assistant']
    system, user, answer = [m['content'] for m in r['messages']]
    prompts[k] = system + '\n\n' + user
    answers[k] = answer
    quote = float(re.search(r'^Crowd probability for Yes: ([\d.]+)$', user, re.M)[1])
    assert quote == source['crowd_probability']
    m = re.fullmatch(r'RATIONALE:\s*(.+?)\s*PROBABILITY:\s*(\d*\.?\d+)', answer, re.S)
    assert m and 0 <= float(m[2]) == r['probability'] <= 1
    why = reasons[k] = m[1].strip()
    assert 1 <= len(why.split()) <= 80
    if len(why.split()) < 15:
        flags['under_15_words'].append(k)
    if abs(quote - r['probability']) >= 0.2 - 1e-12:
        flags['move_at_least_20pp'].append(k)
    if r['probability'] in (0, 1):
        flags['endpoint'].append(k)
    if re.search(r'\b(?:as an AI|I cannot forecast|CASE \d+|ground truth|known outcome)\b', why, re.I):
        flags['meta_language'].append(k)
    if set(re.findall(r'(?<!\d)(?:19|20)\d\d(?!\d)', why)) - set(re.findall(r'(?<!\d)(?:19|20)\d\d(?!\d)', user)):
        flags['year_absent_from_prompt'].append(k)
    if re.search(r'(\b(?:\w+\s+){5,})\1', why, re.I):
        flags['repeated_phrase'].append(k)

counts = Counter(reasons.values())
flags['exact_duplicate_text'] = [k for k in ids if counts[reasons[k]] > 1]
rep = read('../fresh_replication/manifest.jsonl')
rest = read('manifest.jsonl')
assert len(rep) == 225 and len(rest) == 825
batches = defaultdict(list)
for m in rep:
    assert digest(prompts[m['id']]) == m['prompt_hash']
    batches['rep'+m['batch']].append(m['id'])
for m in rest:
    batch = m['batch']
    assert batch not in batches
    batches[batch] = m['ids']
    packet = '\n\n'.join(f'CASE {i}\n'+prompts[k] for i,k in enumerate(m['ids'], 1))
    assert digest(packet) == m['sha256']
assert Counter(k for group in batches.values() for k in group) == Counter(ids)
for name, group in batches.items():
    assert len({by_id[k]['family'] for k in group}) == len(group)
    assert all(by_id[k]['batch'] == name for k in group)
    path = (Path('../fresh_replication/responses') / (name[3:]+'.txt')
            if name.startswith('rep') else Path('responses') / (name+'.txt'))
    chunks = re.split(r'(?m)^CASE (\d+)\s*\n', path.read_text().strip())
    assert not chunks[0] and len(chunks) == 2*len(group)+1
    for i,k in enumerate(group, 1):
        assert chunks[2*i-1] == str(i) and chunks[2*i].strip() == answers[k]
report = dict(verified=len(ids), families=len(set(r['family'] for r in rows)),
              replication=len(rep), new_batches=len(rest),
              train_sha256=hashlib.sha256(Path('train.jsonl').read_bytes()).hexdigest(),
              checks=['under_15_words','move_at_least_20pp','endpoint','meta_language',
                      'year_absent_from_prompt','repeated_phrase','exact_duplicate_text'],
              flagged_rows=len(set(k for group in flags.values() for k in group)),
              review_ids=flags)
print({k:v for k,v in report.items() if k!='review_ids'})
print({k:len(v) for k,v in flags.items()})
print(json.dumps(report, indent=2), file=open('quality_review.json','w'))
