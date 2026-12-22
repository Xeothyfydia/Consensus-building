from pathlib import Path
import hashlib,json,re
src=Path('../e17f')
sha=lambda t:hashlib.sha256(t.encode()).hexdigest()
plan={}
for k,b in json.loads((src/'plan.json').read_text()).items():
 if b['arm']!='fresh':continue
 text=(src/k/'in').read_text()
 assert sha(text)==b['sha']
 pat=r'(?m)^Crowd probability for Yes: ([0-9.]+)$'
 assert list(map(float,re.findall(pat,text)))==[c['crowd'] for c in b['cases']]
 hidden=re.sub(pat,'Crowd probability for Yes: unavailable',text)
 assert not re.search(r'(?i)crowd probability (?:is|for yes: [0-9])',hidden)
 key=k[:2];dest=Path(key);dest.mkdir(exist_ok=True)
 if (dest/'in').exists():assert (dest/'in').read_text()==hidden
 else:(dest/'in').write_text(hidden)
 plan[key]=dict(arm='hidden',sha=sha(hidden),source=k,source_sha=b['sha'],cases=[{t:c[t] for t in ['id','family','group']} for c in b['cases']])
 assert len(set(c['family'] for c in b['cases']))==len(b['cases'])
cases=[c for b in plan.values() for c in b['cases']]
assert len(cases)==len(set(c['id'] for c in cases))==149 and len(set(c['family'] for c in cases))==34
Path('plan.json').write_text(json.dumps(plan,indent=2))
print(len(cases),len(plan))
