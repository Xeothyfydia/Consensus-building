from source_dependence import *
import sys
base=Path('/tmp/source-workers')
items=list(packets())
assert sha(json.dumps([(r['checkpoint_id'],p) for r,p in items],sort_keys=True))=='1319eecc3d2b155fbd02353f741451159bcc1534901d40535d911ef203f065cf'
frozen=HERE/'source_worker_answers.jsonl'
if sys.argv[1:]==['score']:
    rows=list(map(json.loads,frozen.read_text().splitlines()))
    for row, (i,arm,letter,r,p) in zip(rows,((i,arm,letter,r,p) for i in range(6) for arm,letter in zip(ARMS,'ab') for r,p in items[i::6]),strict=True):
        assert row['worker']==f'/root/teacher_research/b{i}{letter}' and row['id']==r['checkpoint_id']
        assert row['arm']==arm and row['prompt_sha256']==sha(p[arm])
        assert 0<=row['probability']<=1 and row['probability']==float(row['answer'].split('PROBABILITY:')[-1])
    report(items,rows)
    sys.exit()
for i in range(6):
    for arm,letter in zip(ARMS,'ab'):
        folder=base/f'{i}{letter}'
        folder.mkdir(exist_ok=True,parents=True)
        (folder/'packet.json').write_text(json.dumps([p[arm] for _,p in items[i::6]],ensure_ascii=False,indent=2))

if len(sys.argv)>1:
    import re
    data=[]
    for i in range(6):
        for arm,letter in zip(ARMS,'ab'):
            folder=base/f'{i}{letter}'
            results=json.loads((folder/'out.json').read_text())
            for (row,prompts),answer in zip(items[i::6],results,strict=True):
                match=re.fullmatch(r'RATIONALE:\s*(.+?)\s*PROBABILITY:\s*(\d*\.?\d+)',answer.strip(),re.S)
                assert match and 0<=float(match[2])<=1
                data.append(dict(id=row['checkpoint_id'],arm=arm,worker=f'/root/teacher_research/b{i}{letter}',
                                 prompt_sha256=sha(prompts[arm]),answer=answer,probability=float(match[2])))
    frozen=HERE/'source_worker_answers.jsonl'
    content=''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data)
    if sys.argv[1]=='freeze':
        with frozen.open('x') as f:
            f.write(content)
        print(sha(content))
