"""E38 family-weighted planning under resampled centered validation effects."""
from transfer import inputs,np
g,y,p,_=inputs()
f=np.array([r['family'] for r in g])
rng=np.random.default_rng(38)
for model in ['student','codex']:
    d=(p['crowd']-y)**2-(p[model]-y)**2
    a=np.array([d[f==name].mean() for name in np.unique(f)])
    print(model,'observed mean, SD',a.mean(),a.std(ddof=1))
    noise=(a-a.mean())*np.sqrt(len(a)/(len(a)-1))
    print('families, null rejection, power at .002 .005 .010')
    for n in [33,50,75,100,150,200,300,500,1000]:
        counts=np.zeros(4)
        for _ in range(20):
            x=rng.choice(noise,(1000,n))
            delta=x.mean(axis=1)[:,None]+np.array([0,.002,.005,.010])
            cutoff=1.96*noise.std()/np.sqrt(n)
            counts+=(np.abs(delta)>cutoff).sum(axis=0)
        print(n,*np.round(counts/20000,4))
