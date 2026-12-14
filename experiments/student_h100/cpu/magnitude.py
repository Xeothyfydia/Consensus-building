"""E31. Magnitudes in absolute percentage points. Signed Brier gain is crowd minus model."""
from consistency import pairs, clusters, ci, np

def correlation(x,y,w,ix):
    def avg(z):return w@np.bincount(ix,weights=z)/(w@np.bincount(ix))
    a,b=avg(x),avg(y)
    scale=np.sqrt(np.maximum(0,avg(x*x)-a*a)*np.maximum(0,avg(y*y)-b*b))
    valid=scale>0
    samples=(avg(x*y)-a*b)[valid]/scale[valid]
    return np.round([np.corrcoef(x,y)[0,1],*np.quantile(samples,[.025,.975])],5)

def analyze(group):
    arr=lambda k:np.array([r[k] for r in group])
    d=abs(arr('delta'))
    fam=arr('family')
    gain=arr('gain')
    q=arr('quality')
    band=np.searchsorted([0,1,3,5,10],d,side='left')
    print('band n families quality consistency helped hurt gain [95%] total_gain')
    for j,label in enumerate(['hold','0-1','1-3','3-5','5-10','>10']):
        keep=band==j
        n=keep.sum()
        if n==0:
            print(label,0)
            continue
        w,i=clusters(fam[keep])
        g=gain[keep]
        print(label,n,w.shape[1],round(q[keep].mean(),2),round(arr('score')[keep].mean(),3),
              sum(g>0),sum(g<0),ci(w,i,g) if w.shape[1]>1 else str(g.mean()),round(g.sum(),5))
    print('stored moves matching displayed quote',sum((d>0)&(arr('answer')==arr('shown'))))
    for name,keep in [('all',d>=0),('moves',d>0),('over1pp',d>1),('movesOutsideBrazil',(d>0)&(fam!='brazil-elections-2026'))]:
        w,i=clusters(fam[keep])
        print(name,keep.sum(),'quality vs size',correlation(q[keep],d[keep],w,i),
              'quality vs gain',correlation(q[keep],gain[keep],w,i),
              'excluding consistency vs gain',correlation(arr('without_consistency')[keep],gain[keep],w,i))
    # Exploratory conditional analysis. No outcome-based threshold tuning.
    for label,keep in [('moves',d>0),('movesOutsideBrazil',(d>0)&(fam!='brazil-elections-2026'))]:
        w,i=clusters(fam[keep])
        print(label,'help rate',ci(w,i,(gain[keep]>0).astype(float)),'gain',ci(w,i,gain[keep]))
if __name__=='__main__':
    for model,group in pairs().items():
        print(model)
        analyze(group)
    base,student=pairs().values()
    b,s=[np.array([r['delta'] for r in a]) for a in (base,student)]
    advantage=np.array([r['gain']-t['gain'] for r,t in zip(student,base)])
    families=np.array([r['family'] for r in base])
    for name,m in [('both within 10pp',(abs(b)<=10)&(abs(s)<=10)),('base over 10pp',abs(b)>10),('base within 10pp',abs(b)<=10)]:
        print(name,m.sum(),'student gain vs base',ci(*clusters(families[m]),advantage[m]),'sum',advantage[m].sum())
    for group in [base,student]:
        m=np.array([r['answer']!=r['shown'] for r in group])
        g=np.array([r['gain'] for r in group])
        q=np.array([r['quality'] for r in group])
        print(group[0]['model'],'displayed moves, helped, hurt',m.sum(),sum(g[m]>0),sum(g[m]<0),
              'quality vs gain',correlation(q[m],g[m],*clusters(families[m])))
