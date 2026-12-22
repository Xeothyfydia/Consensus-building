from pathlib import Path
import json,sys,re,hashlib,ast,collections
sys.path.insert(0,'/workspace/work/run17de/experiments/student_h100/e17de')
import run
for x in ast.parse(Path('/workspace/work/data-quality/experiments/student_h100/e40.py').read_text()).body:
 if isinstance(x,ast.Assign) and x.targets[0].id in ('SYSTEM','FIELD','END'):globals()[x.targets[0].id]=ast.literal_eval(x.value)
rows=run.prepare()
assert run.digest(rows)=='9491410c16a25050b5a6463ac957d2fc4d91840734f6945d4c1830fd3c407bd8'
sha=lambda x:hashlib.sha256(x.encode()).hexdigest()
by=collections.defaultdict(list)
for r in rows:
 if r['cohort']!='primary':continue
 sysmsg,u=[m['content'] for m in r['original' if r['route']=='full' else 'other']]
 pre,q,rest=re.split(r'\nAs of \d{4}-\d\d-\d\d, the crowd probability is ([0-9.]+)\.\n',u)
 facts,p,_=re.split(r'The crowd probability for Yes is ([0-9.]+)\. ',rest)
 assert q==p and float(q)==r['crowd']
 body=pre.rstrip()+'\n\nHARD NUMBERS\n'+facts.strip().split('\n\n',1)[1]
 by[r['family']].append(dict(id=r['id'],family=r['family'],crowd=r['crowd'],group='changed' if r['route']=='full' else 'repeated',original=sysmsg+'\n\n'+u,fresh='\n\n'.join([SYSTEM,body,FIELD+q,END])))
g=[[] for i in range(12)]
for f,rr in sorted(by.items(),key=lambda x:(-len(x[1]),x[0])):
 for i,r in zip(sorted(range(12),key=lambda i:(len(g[i]),sha(f+str(i)))),sorted(rr,key=lambda r:sha(r['id']))):g[i].append(r)
assert len(by)==34 and sum(map(len,g))==149
manifest={}
for i,group in enumerate(g):
 for j,a in enumerate(['original','fresh']):
  k=f'{i:02d}{"ab"[j^(i%2)]}'
  path=Path(k);path.mkdir(exist_ok=True)
  packet='\n\n'.join(f'CASE {n}\n'+r[a] for n,r in enumerate(group,1))
  (path/'in').write_text(packet)
  manifest[k]=dict(arm=a,sha=sha(packet),cases=[{t:r[t] for t in ['id','family','crowd','group']} for r in group])
Path('plan.json').write_text(json.dumps(manifest,indent=2))
