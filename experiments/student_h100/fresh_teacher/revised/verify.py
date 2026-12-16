"""Verify frozen repairs and materialize a distinct training file only on success."""
import csv, json, re, hashlib, sys
from pathlib import Path

if not __debug__:
    raise RuntimeError('Checks require Python without -O')
here = Path(__file__).resolve().parent
source = here.parent/'train.jsonl'
sha = lambda data: hashlib.sha256(data).hexdigest()
assert sha(source.read_bytes()) == '4c8f28415be1fcaeaead8faf7ba0e4497bfe16a3633e0bf1bfbdb41d236f7ab1'
approved = here/'approved.jsonl'
assert sha(approved.read_bytes()) == '8e45cb6cf7d781ef8bed440aa699a1a54019d9764c300127feffe5c15e61dff9'
with (here.parent/'grounding/review.csv').open() as f:
    expected = {r['checkpoint_id'] for r in csv.DictReader(f) if r['recommendation']=='reforecast'}
patch = {r['checkpoint_id']:r for r in map(json.loads,approved.read_text().splitlines())}
assert len(expected)==42 and set(patch)==expected and len(approved.read_text().splitlines())==42
rows = source.read_text().splitlines(keepends=True)
seen, answers, packets, families = set(), set(), {}, {}
moves = []
for i,line in enumerate(rows):
    r = json.loads(line)
    k = r['checkpoint_id']
    assert k not in seen and r['split']=='train'
    seen.add(k)
    if k not in patch:
        continue
    x = patch[k]
    m = r['messages']
    assert [a['role'] for a in m]==['system','user','assistant']
    batch = x['batch']
    fam = families.setdefault(batch,set())
    assert r['family'] not in fam
    fam.add(r['family'])
    packet = packets.setdefault(batch,{})
    assert x['case'] not in packet
    packet[x['case']] = 'CASE '+str(x['case'])+'\n'+'\n\n'.join(t['content'] for t in m[:2])
    answer = x['answer']
    match = re.fullmatch(r'RATIONALE: ([^\n]+)\nPROBABILITY: (\d+\.\d+)',answer)
    assert match and 1<=len(match[1].split())<=80 and x['review']
    assert answer!=m[2]['content'] and answer not in answers
    answers.add(answer)
    assert all(y in packet[x['case']] for y in re.findall(r'\b(?:19|20)\d\d\b',match[1]))
    p = float(match[2])
    assert 0<p<1
    crowd = float(m[1]['content'].split('Crowd probability for Yes: ')[1].split()[0])
    moves.append(abs(p-crowd))
    r.update(batch=batch,probability=p)
    m[2]['content']=answer
    rows[i]=json.dumps(r,ensure_ascii=False)+'\n'
assert len(rows)==len(seen)==2061 and len(answers)==42 and len(packets)==35
# The original two-case packet supplied the second accepted response only.
assert set(packets['repair-1'])=={2}
packets['repair-1'][1]=packets['repair-ca'][1]
for x in patch.values():
    group=packets[x['batch']]
    packet='\n\n'.join(group[j] for j in range(1,len(group)+1))
    assert sha(packet.encode())==x['packet_sha256']
data=''.join(rows).encode()
print('verified',len(answers),'unchanged quotes',moves.count(0),'max move',max(moves),'sha256',sha(data))
target=here/'train.jsonl'
if '--export' in sys.argv and not target.exists():
    with target.open('xb') as f:
        f.write(data)
if target.exists():
    assert target.read_bytes()==data
