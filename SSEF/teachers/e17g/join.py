from pathlib import Path
import pandas as pd, numpy as np, json,hashlib
def verify(folder):
 for f,h in json.loads((folder/'freeze.json').read_text()).items():
  assert hashlib.sha256((folder/f).read_bytes()).hexdigest()==h
 return pd.DataFrame(json.loads((folder/'forecasts.json').read_text())).set_index('id')
x=verify(Path('.'));f=verify(Path('../e17f')).loc[x.index]
assert (x.family==f.family).all()
a=pd.DataFrame.from_dict(json.load(open('../e17f/join.json')),orient='index').loc[x.index]
d=pd.DataFrame(index=x.index);d['Question']=a.question;d['Family']=x.family;d['Outcome']=a.y;d['Crowd']=f.crowd;d['E17F revised']=f.fresh;d['E17F original']=f.original
def read(path):
 z=pd.read_csv(path,float_precision='round_trip')
 if 'split' in z:z=z.query("split=='test'")
 z=z.set_index('id').loc[x.index]
 assert len(z)==149 and (z.family==x.family).all() and np.allclose(z.crowd,d.Crowd) and (z.y==a.y).all()
 return z
z=read('../niche/ta/inputs.csv')
assert np.allclose(a.E17D,z['A40 E17D']) and np.allclose(a.E17E,z['A40 E17E'])
for k,p in {'Full':a.E17D,'Removed':a.E17E,'E09R':z['A40 E17B A'],'E09P':z['A40 E09P']}.items():
 n='A40 Qwen 2B '+k;d[n]=p;l=.2*f.crowd*(1-f.crowd);d[n+' cap']=f.crowd+(p-f.crowd).clip(-l,l)
for k in ['H100 old_R','H100 old_P','H100 fresh_R','H100 fresh_P','A40 E17B B','A40 E17B C','A40 E17B D']:d[k]=z[k]
w=read('../weekanalysis/forecasts.csv')
assert np.allclose(w.old,d['H100 old_R'])
for k in w:
 if k[0] in 'GQ' or k in ['feedback','feedback_cap5','fresh_cap5','old_cap5']:d[k]=w[k]
e=read('../final18/test.csv')
for k in ['Base 4B','Standard 4B','R 4B','Neutral 4B','E17C 2B']:d['E18 '+k if '4B' in k else k]=e[k].fillna(d.Crowd)
assert not d.isna().any().any()
d.to_csv('references.csv')
