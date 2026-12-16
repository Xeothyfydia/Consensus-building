import sys,json,re
from pathlib import Path
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from codex_pairs import prepare,sha
rows,pairs,_=prepare()
assert sha(json.dumps(pairs,sort_keys=True))=='ea6d0a7e534efd348565a4cecb00af7df36099f3945158b3e37aaa8dd2984bcb'
def facts(r):
    if not r or r['evidence_class']!='hard_numbers':return ''
    return pairs[r['checkpoint_id']]['visible'].split('HARD NUMBERS\n')[1].split('\n\nCrowd probability')[0]
last={}
groups={}
for r in sorted(rows,key=lambda r:r['as_of_utc']):
    old=last.get(r['event_key'])
    last[r['event_key']]=r
    if not facts(old) or not facts(r):continue
    assert old['as_of_utc']<r['as_of_utc']
    k=r['checkpoint_id']
    a=pairs[k]['visible']
    mark='\n\nEnd your reply with exactly'
    context='Earlier numerical evidence from '+old['as_of_utc']+' for comparison only:\n'+facts(old)
    b=a.replace('HARD NUMBERS\n',context+'\n\nCurrent evidence follows.\nHARD NUMBERS\n',1)
    b=b.replace(mark,'\n\nIn your rationale identify what materially changed since the earlier checkpoint before deciding whether to adjust. Give priority to updated measurements and avoid double counting. If no comparison is available, say so and evaluate the current packet alone.'+mark)
    assert b.count('Crowd probability for Yes:')==1 and b.count(mark)==1
    groups.setdefault((r['family'],facts(old)==facts(r)),[]).append((sha(k),r,old,a,b))
batches=[]
for repeat in [False,True]:
    pick=sorted([min(v) for (f,t),v in groups.items() if t==repeat])
    print('repeat',repeat,len(pick))
    for i in range(0,len(pick),5):
        batches.append(pick[i:i+5])
for i,g in enumerate(batches):
    for arm in range(2):
        tag=str(i)+('xy'[(arm+i)%2])
        packet='\n\n'.join('CASE '+str(j)+'\n'+x[3+arm] for j,x in enumerate(g,1))
        p=Path('/tmp/histpilot')/tag
        p.mkdir(parents=True,exist_ok=True)
        (p/'in').write_text(packet)
        print(tag,len(packet))
        if '--prepare' in sys.argv:continue
        dest=here/'responses'/f'{tag}.txt'
        if not dest.exists() and '--collect' in sys.argv:
            dest.parent.mkdir(exist_ok=True)
            with dest.open('x') as f:f.write((p/'out').read_text())
        parts=re.split(r'(?m)^CASE (\d+)\s*\n',dest.read_text().strip())
        assert len(parts)==2*len(g)+1 and not parts[0],tag
        if i==arm==0:records=[]
        for j,(_,r,old,a,b) in enumerate(g,1):
            m=re.fullmatch(r'RATIONALE:\s*(.+?)\s*PROBABILITY:\s*(\d*\.?\d+)',parts[2*j].strip(),re.S)
            assert parts[2*j-1]==str(j) and m and 0<=float(m[2])<=1,(tag,j)
            records.append(dict(id=r['checkpoint_id'],previous=old['checkpoint_id'],arm=arm,
                                prompt=sha((a,b)[arm]),batch=tag,p=float(m[2]),words=len(m[1].split())))
if '--prepare' in sys.argv:sys.exit()
assert len(records)==len({(x['id'],x['arm']) for x in records})==96
frozen=here/'manifest.jsonl'
raw=''.join(json.dumps(x)+'\n' for x in records)
if '--collect' in sys.argv:
    with frozen.open('x') as f:f.write(raw)
assert frozen.read_text()==raw
print('over 80 words',sum(x['words']>80 for x in records))
if '--score' not in sys.argv:sys.exit()
labels=json.loads((here.parent/'validation_labels_DO_NOT_PROMPT.json').read_text())
pred={(x['id'],x['arm']):x['p'] for x in records}
for subset in ['all','changed','repeated']:
    by={}
    for g in batches:
        for _,r,old,a,b in g:
            if subset!='all' and (subset=='repeated')!=(facts(old)==facts(r)):continue
            k=r['checkpoint_id']
            ps=np.array([r['crowd_probability'],pred[k,0],pred[k,1]])
            by.setdefault(r['family'],[]).append((ps-labels[r['event_key']])**2)
    n=np.array(list(map(len,by.values())))
    s=np.array([np.sum(v,axis=0) for v in by.values()])
    idx=np.random.default_rng(42).integers(len(n),size=(10000,len(n)))
    print(subset,n.sum(),len(n))
    for mode,x,w in [('checkpoint',s,n),('family',s/n[:,None],np.ones_like(n))]:
        b=x.sum(0)/w.sum()
        boot=x[idx].sum(1)/w[idx].sum(1)[:,None]
        print(mode,'crowd control comparison',b)
        for j in [0,1]:
            print('gain vs',['crowd','control'][j],round(b[j]-b[2],7),np.quantile(boot[:,j]-boot[:,2],[.025,.975]))
