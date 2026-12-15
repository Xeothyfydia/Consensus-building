import json, sys, re
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from codex_pairs import prepare, sha, score
rows, pairs, _ = prepare()
assert sha(json.dumps(pairs,sort_keys=True))=='ea6d0a7e534efd348565a4cecb00af7df36099f3945158b3e37aaa8dd2984bcb'
families=defaultdict(list)
for r in rows:
    families[r['family']].append(r['checkpoint_id'])
groups=[[] for _ in range(165)]
for family,ids in sorted(families.items(),key=lambda x:(-len(x[1]),x[0])):
    order=sorted(range(165),key=lambda i:(len(groups[i]),sha(family+str(i))))
    for i,k in zip(order,sorted(ids,key=sha)):
        groups[i].append(k)
assert sorted(sum(groups,[]))==sorted(pairs)
root=Path('/tmp/paired-fresh')
out=HERE/'responses'
out.mkdir(exist_ok=True)
records=[]
for i,group in enumerate(groups):
    for j,arm in enumerate(['hidden','visible']):
        name=f'{i:03d}{"ab"[j^(i%2)]}'
        folder=root/name
        folder.mkdir(parents=True,exist_ok=True)
        packet='\n\n'.join(f'CASE {n}\n'+pairs[k][arm] for n,k in enumerate(group,1))
        (folder/'in').write_text(packet)
        dest=out/(name+'.txt')
        src=folder/'out'
        if not (dest.exists() or src.exists()):continue
        raw=(dest if dest.exists() else src).read_text().strip()
        chunks=re.split(r'(?m)^CASE (\d+)\s*\n',raw)
        assert chunks[0]=='' and len(chunks)==1+2*len(group),name
        for n,k in enumerate(group,1):
            assert chunks[n*2-1]==str(n)
            m=re.fullmatch(r'RATIONALE:\s*(.+?)\s*PROBABILITY:\s*(\d*\.?\d+)',chunks[2*n].strip(),re.S)
            assert m and 0<=float(m[2])<=1 and m[1].strip() and m[1].count('PROBABILITY:')==0,name
            records.append(dict(id=k,arm=arm,model='inherited Codex, snapshot unverified',batch=name,prompt_sha256=sha(pairs[k][arm]),rationale=m[1],probability=float(m[2])))
        if not dest.exists():dest.write_text(raw+'\n')
print('valid forecasts',len(records),'sessions',len(list(out.glob('*.txt'))))
if len(records)==998 and '--score' in sys.argv:
    path=HERE/'forecasts.jsonl'
    path.write_text(''.join(json.dumps(r)+'\n' for r in records))
    score(path)
