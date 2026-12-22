import pandas as pd,numpy as np,hashlib,json
from pathlib import Path
for file,h in json.load(open('freeze.json')).items():assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==h
x=pd.DataFrame(json.load(open('forecasts.json'))).set_index('id')
d=pd.read_csv('references.csv',float_precision='round_trip').set_index('id').loc[x.index]
assert len(x)==x.index.nunique()==149 and (x.family==d.Family).all() and x.family.nunique()==34
assert x.hidden_rationale.str.split().str.len().between(1,80).all()
d.insert(3,'E17G hidden',x.hidden)
p=d.iloc[:,3:]
assert p.ge(0).all().all() and p.le(1).all().all() and d.Outcome.isin([0,1]).all()
l=p.sub(d.Outcome,axis=0)**2
g=l.groupby(d.Family).mean()
n=len(g);w=np.random.default_rng(42).multinomial(n,[1/n]*n,10000)
counts=d.Family.value_counts().loc[g.index].values
out=[]
for weight,mass in [('Family',np.ones(n)),('Checkpoint',counts)]:
 vals=np.average(g,axis=0,weights=mass)
 dif=g.values[:,[0]]-g.values
 lo,hi=np.quantile((w@(mass[:,None]*dif))/(w@mass)[:,None],[.025,.975],axis=0)
 for j,k in enumerate(g):
  out.append([weight,k,vals[j],vals[0]-vals[j],1-vals[j]/vals[0],lo[j],hi[j],(dif[:,j]>1e-12).sum(),(dif[:,j]<-1e-12).sum()])
scores=pd.DataFrame(out,columns=['Weight','Forecaster','Brier','Gain','Relative gain','95% low','95% high','Family wins','Family losses'])
scores.to_csv('scores.csv',index=False)
print(scores.query("Forecaster in ['Crowd','E17G hidden','E17F revised','E17F original','A40 Qwen 2B E09R','H100 old_R','G3_E09R_cap5','Q4_E09R_cap5']").round(6).to_string(index=False))
print(scores.query("Weight=='Family'").sort_values('Brier').head(5).round(6))
print('smaller models',scores.query("Weight=='Family'").iloc[4:].Gain.describe())
r=d.iloc[:,:7].join(x[['group','hidden_session','hidden_rationale']])
g.insert(0,'N',counts)
with pd.ExcelWriter('E17G.xlsx',engine='xlsxwriter') as writer:
 b=writer.book;guide=b.add_worksheet('Guide');guide.set_column(0,0,103)
 for i,line in enumerate(Path('README.txt').read_text().splitlines()):
  guide.write(i,0,line,b.add_format({'bold':i==0,'font_color':'white' if not i else '#18344B','bg_color':'#17344B' if not i else ('#ECF5F6' if i%2 else '#FAFAFA'),'text_wrap':True,'valign':'vcenter'}));guide.set_row(i,40)
 for title,a in [('Scores',scores),('Forecasts',r.reset_index()),('Families',g.reset_index()),('Predictions',d.reset_index())]:
  a.to_excel(writer,sheet_name=title,index=False);s=writer.sheets[title];s.freeze_panes(1,2);s.autofilter(0,0,len(a),len(a.columns)-1)
  for i,k in enumerate(a):
   sz=85 if k=='hidden_rationale' else 50 if k in ['Question','Family'] else 31 if k in ['Forecaster','id'] else max(14,len(k)+4)
   f={'valign':'vcenter'}
   if k in ['hidden_rationale','Question','Family']:f['text_wrap']=True
   if a[k].dtype.kind=='f':f['num_format']='0.00%' if k=='Relative gain' else '0.000000'
   s.set_column(i,i,sz,b.add_format(f))
   s.write(0,i,k,b.add_format({'bg_color':'#163650','font_color':'white','bold':True}))
  if title!='Scores':
   for j in range(1,len(a)+1):s.set_row(j,115 if title=='Forecasts' else 44)
