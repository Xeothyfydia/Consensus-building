from pathlib import Path
import hashlib,re,json
H=lambda f:hashlib.sha256(Path(f).read_bytes()).hexdigest()
files=['plan.json','prepare.py','freeze.py','protocol.md']
data={}
for k,b in json.loads(Path('plan.json').read_text()).items():
 assert H(k+'/in')==b['sha']
 if not Path(k+'/out').is_file():continue
 files.extend([k+'/in',k+'/out'])
 answers=re.split(r'(?m)^CASE (\d+)\s*\n',Path(k+'/out').read_text().strip())
 assert len(answers)==1+2*len(b['cases']) and not answers[0],k
 assert len(set(c['family'] for c in b['cases']))==len(b['cases'])
 for n,c in enumerate(b['cases'],1):
  assert answers[2*n-1]==str(n)
  m=re.fullmatch(r'RATIONALE: *([^\n]+)\s*PROBABILITY: *([\d.]+)',answers[2*n].strip())
  assert m and 0<=float(m[2])<=1,(k,n)
  if len(m[1].split())>80: print('long',k,n)
  d=data.setdefault(c['id'],dict(c))
  a=b['arm']
  assert a not in d and all(d[t]==c[t] for t in c)
  d.update({a:float(m[2]),a+'_rationale':m[1],a+'_session':k})
print('Validated',sum(a in x for x in data.values() for a in ('original','fresh')))
if len(data)==149 and all('original' in r and 'fresh' in r for r in data.values()):
 files.append('forecasts.json')
 for name,v in [('forecasts.json',list(data.values())),('freeze.json',None)]:
  s=json.dumps(v if v else {f:H(f) for f in files},indent=2,ensure_ascii=False)
  if Path(name).exists():assert Path(name).read_text()==s
  else:Path(name).write_text(s)
 print('Frozen',H('freeze.json'))
