from calibration import DATA,rows,np,HERE,json
import re,csv,collections
def blocks(r):
    u=r['messages'][1]['content'].split('The crowd probability for Yes is')[0]
    pre,_,post=u.partition('HARD NUMBERS\n')
    return tuple(tuple(x for x in s.splitlines() if x.startswith('- ')) for s in (pre,post))
g=[r for r in rows(DATA/'inputs.jsonl.gz') if r['split']=='validation']
prev={}
pairs=[]
for i in sorted(range(len(g)),key=lambda i:(g[i]['event_key'],g[i]['as_of_utc'])):
    k=g[i]['event_key']
    j=prev.get(k)
    prev[k]=i
    t,b=blocks(g[i])
    if j is None: tag='first'
    else:
        u,a=blocks(g[j])
        if a==b: tag='repeated' if b else 'no_numbers'
        elif not b: tag='removed'
        elif i in (383,403,440,265,445,430):tag='GDP_revision'
        elif i in (420,398,425):tag='same_GDP_value'
        elif i in (225,270,272,276,277,278,220,221,372,373,22,232,330,36,148,1):tag='context_or_rotation'
        else: tag='new_measure'
    pairs.append((i,j,tag,'first' if j is None else 'changed' if t!=u else 'same'))
assert len(prev)==101
with open(HERE/'fresh.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['id','previous','numbers','timeline','family'])
    for i,j,tag,tl in pairs:
        w.writerow([g[i]['checkpoint_id'],g[j]['checkpoint_id'] if j is not None else '',tag,tl,g[i]['family']])
from transfer import inputs,clusters
rows,y,p,ok=inputs()
assert rows==g
for kind in ('numbers','timeline'):
    for label in sorted(set(r[2 if kind=='numbers' else 3] for r in pairs)):
        group=[r for r in pairs if r[2 if kind=='numbers' else 3]==label]
        i=np.array([r[0] for r in group])
        fam=[g[k]['family'] for k in i]
        print(kind,label,len(i),len(set(fam)),end=' ')
        gain=(p['crowd']-y)**2-(p['student']-y)**2
        print('student gain',round(gain[i].mean(),6),end=' ')
        if label=='first':
            print()
            continue
        j=np.array([r[1] for r in group])
        def shift(m):
            a=p[m]-p['crowd']
            return np.round(a[i]-a[j],8)
        s,c=shift('student'),shift('codex')
        moved=(s!=0)&(c!=0)
        print('both move, same sign',sum(moved),sum(s*c>0),'correlation',round(np.corrcoef(s,c)[0,1],3) if len(s)>2 and s.std()*c.std()>0 else None)
for tag in ('new_measure','repeated'):
    for omit in (False,True):
        keep=[i for i,j,t,_ in pairs if t==tag and (not omit or g[i]['family']!='brazil-elections-2026')]
        w,ix=clusters([g[i]['family'] for i in keep])
        count=np.bincount(ix)
        total=np.bincount(ix,weights=gain[keep])
        print(tag,'exclude Brazil',omit,len(keep))
        for label,x,n in [('checkpoint',total,count),('family',total/count,np.ones_like(count))]:
            print(label,np.round([x.sum()/n.sum(),*np.quantile((w@x)/(w@n),[.025,.975])],6))
