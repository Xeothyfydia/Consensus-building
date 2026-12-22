import json,hashlib,gzip,zipfile
from pathlib import Path
import pandas as pd,numpy as np
for file,h in json.loads(Path('freeze.json').read_text()).items():assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==h
df=pd.DataFrame(json.loads(Path('forecasts.json').read_text())).set_index('id')
assert df.index.is_unique and len(df)==149 and df.family.nunique()==34
if not Path('join.json').exists():
 root=Path('/workspace/work/run17de/experiments/student_h100')
 rows=json.load(gzip.open(root/'weekend/blind.json.gz'))
 z=zipfile.ZipFile('/tmp/de17.zip')
 for file,h in json.loads(z.read('freeze.json')).items():assert hashlib.sha256(z.read(file)).hexdigest()==h
 y=json.loads((root/'e17b/outcomes.json').read_text())
 de={a:{r['id']:r['p'] for r in json.loads(z.read(a+'.json'))} for a in ('E17D','E17E')}
 join={r['id']:dict(y=y[r['id'].rsplit('@',1)[0]],numeric=r['numeric'],question=r['messages'][1]['content'].split('Question: ')[1].split('\n')[0],**{a:d[r['id']] for a,d in de.items()}) for r in rows if r['cohort']=='primary'}
 Path('join.json').write_text(json.dumps(join,indent=2))
df=df.join(pd.DataFrame.from_dict(json.loads(Path('join.json').read_text()),orient='index'))
assert not df.isna().any().any()
models=['crowd','original','fresh','E17D','E17E']
scores=[];behavior=[];families=[]
for name,g in [('all',df),*df.groupby('group'),('numeric',df[df.numeric]),('other change',df[(df.group=='changed')&~df.numeric])]:
 if g.empty:continue
 loss=g[models].sub(g.y,axis=0)**2
 h=loss.groupby(g.family).mean()
 families.append(h.assign(subset=name,n=g.groupby('family').size()))
 n=len(h);w=g.groupby('family').size().values
 draws=np.random.default_rng(42).multinomial(n,np.full(n,1/n),10000)
 for a in models[1:]:
  d=loss.crowd-loss[a]
  behavior.append([name,a,len(g),sum(d>0),sum(d<0),sum(d==0),100*(g.crowd-g[a]).abs().mean()])
 for mode,weights in [('family',np.ones(n)),('checkpoint',w)]:
  for a,b in [(a,'crowd') for a in models[1:]]+[('fresh','original'),('E17D','E17E'),('original','E17D')]:
   delta=(h[b]-h[a]).values
   est=lambda v:np.average(v,weights=weights)
   ci=np.quantile(draws@(weights*delta)/(draws@weights),[.025,.975])
   scores.append([name,mode,len(g),n,a,b,est(h[a]),est(h[b]),est(delta),*ci])
   if mode=='family' or name=='all':print(name,mode,len(g),n,a,b,*np.round([est(h[a]),est(delta),*ci],6))
summary=pd.DataFrame(scores,columns='Subset Weight Cases Families Model Reference Brier Ref_Brier Gain Lower95 Upper95'.split())
beh=pd.DataFrame(behavior,columns='Subset Model Cases Helped Hurt Unchanged Mean_abs_pp'.split())
print(beh.head(12))
fam=pd.concat(families).reset_index()
fam['D_vs_crowd']=fam.crowd-fam.E17D
for t in ['changed','repeated']:
 u=fam[fam.subset==t].set_index('family').D_vs_crowd
 print(t,u.sort_values().iloc[[0,-1]],u.drop(u.abs().idxmax()).mean())
with pd.ExcelWriter('E17F.xlsx',engine='xlsxwriter',engine_kwargs={'options':{'strings_to_urls':False,'strings_to_formulas':False}}) as w:
 for k,t in [('Scores',summary),('Moves vs crowd',beh),('Families',fam),('Forecasts',df.reset_index())]:
  t.to_excel(w,sheet_name=k,index=False)
  ws=w.sheets[k];ws.freeze_panes(1,2);ws.autofilter(0,0,len(t),len(t.columns)-1)
  for j,c in enumerate(t):
   width=64 if c in ('question','original_rationale','fresh_rationale') else 42 if c in ('family','id') else 17
   ws.set_column(j,j,width,w.book.add_format({'text_wrap':width>40,'valign':'top','num_format':'0.000000' if t[c].dtype.kind=='f' else 'General'}))
  if k=='Forecasts':ws.set_default_row(108)
  if k=='Families':ws.set_default_row(33)
v=pd.read_csv('validation.csv')
v['group']=np.where(v['change']=='repeated','repeated','changed')
assert (v.group=='changed').sum()==103 and not set(v.family)&set(df.family)
v['E17D']=v.full
results=[];samples=[]
for label,t,model,seed in [('validation',v,'E17D',41),('test',df,'E17D',42),('test',df,'original',42),('test',df,'fresh',42)]:
 t=t.copy();t['gain']=(t.crowd-t.y)**2-(t[model]-t.y)**2
 h=t.groupby(['family','group']).gain.mean().unstack()
 n=len(h);draw=np.random.default_rng(seed).multinomial(n,np.full(n,1/n),10000)
 boot=draw@h.fillna(0).values/(draw@h.notna().values)
 diff=boot[:,0]-boot[:,1]
 point=h.changed.mean()-h.repeated.mean()
 results.append([label,model,*h.mean(),point,*np.nanquantile(diff,[.025,.975])])
 samples.append((point,diff))
 print(label,model,results[-1],t.groupby('group').gain.agg(['count','mean']))
 for k,g in t.groupby('group'):
  print(k,(g.gain>0).sum(),(g.gain<0).sum(),g.loc[g.gain>0,'gain'].mean(),g.loc[g.gain<0,'gain'].mean())
print('test minus validation',samples[1][0]-samples[0][0],np.nanquantile(samples[1][1]-samples[0][1],[.025,.975]))
pd.DataFrame(results,columns=['Split','model (validation E17D = E09M full)','Changed','Repeated','Difference','Low','High']).to_csv('interaction.csv',index=False)
for t in [v,df]:
 t=t.copy();t['gain']=(t.crowd-t.y)**2-(t.E17D-t.y)**2
 h=t.groupby(['family','group']).gain.mean().unstack().dropna()
 d=(h.changed-h.repeated).values
 print('within',len(d),d.mean(),np.quantile(np.random.default_rng(42).choice(d,(10000,len(d))).mean(1),[.025,.975]))
import openpyxl
wb=openpyxl.load_workbook('E17F.xlsx')
ws=wb.create_sheet('Evidence comparison')
ws.append(['Split','Model','Changed gain','Repeated gain','Difference','Lower95','Upper95'])
for row in results:
 if row[0]=='validation':row[1]='E09M full'
 ws.append(row)
for c in 'ABCDEFG':ws.column_dimensions[c].width=20
ws.freeze_panes='B2'
wb.save('E17F.xlsx')
