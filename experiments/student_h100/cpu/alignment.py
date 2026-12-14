from calibration import training,json,HERE
import re,collections,csv,random
teacher={r['checkpoint_id']:r for r in map(json.loads,open(HERE.parents[2]/'training_data/multi_checkpoint_teacher/train.jsonl'))}
def lines(s):
    return set(x.strip() for x in s.splitlines() if x.startswith('- '))
def nums(s):
    return set(re.findall(r'\b\d+(?:\.\d+)?%?',s))
groups=collections.defaultdict(list)
cases={}
for r in training():
    k=r['checkpoint_id']
    t=teacher[k]
    a=t['messages'][1]['content']
    b=r['messages'][1]['content']
    why=t['messages'][-1]['content'].split('PROBABILITY:')[0]
    added=lines(b)-lines(a)
    removed=lines(a)-lines(b)
    same=t['messages'][:2]==r['messages']
    tag='unchanged' if same else 'both' if added and removed else 'added' if added else 'removed' if removed else 'other'
    missing=bool((nums(why)&nums(a))-nums(b))
    absence=bool(added and re.search(r'\b(no |lack|without |nothing |only |absen|not (?:give|provide|supply))',why,re.I))
    groups[r['family']].append((k,tag,missing,absence))
    cases[k]=(why,added,removed)
allrows=sum(groups.values(),[])
print(collections.Counter(x[1:] for x in allrows))
assert sum(tag=='added' for _,tag,_,_ in allrows)==953
with open(HERE/'alignment.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['family','n','added','added_fraction','absence_screen','flag_fraction_of_added'])
    for name,g in sorted(groups.items()):
        n=sum(x[1]=='added' for x in g)
        flags=sum(x[3] for x in g)
        w.writerow([name,len(g),n,round(n/len(g),4),flags,round(flags/n,4) if n else ''])
rng=random.Random(19)
sample=[]
for tag,flag in [('added',True),('added',False),('unchanged',False)]:
    pools={name:[k for k,t,_,a in g if t==tag and a==flag] for name,g in groups.items()}
    for name in rng.sample([k for k,v in pools.items() if v],6):
        k=rng.choice(pools[name])
        sample.append(k)
        why,add,rem=cases[k]
        print(len(sample),name,why[11:195],sorted(add or lines(teacher[k]['messages'][1]['content']))[0][:120] if add or lines(teacher[k]['messages'][1]['content']) else 'none')
(HERE/'alignment_sample.json').write_text(json.dumps(sample,indent=2))
with open(HERE/'alignment_flags.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['checkpoint','family','added_lines','broad_screen','no_dated_observation_with_date'])
    for name,g in sorted(groups.items()):
        for k,t,_,a in g:
            why,add,_=cases[k]
            if t=='added':
                stale='no dated observation' in why and any(re.search(r'20[12]\d-\d\d-\d\d',x) for x in add)
                w.writerow([k,name,len(add),int(a),int(stale)])
