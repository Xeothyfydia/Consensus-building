"""E35. Retain job 784 base fallback and use exact crowd quotes for scoring."""
from transfer import inputs,clusters,np
import re
g,y,p,parsed=inputs()
q=p['crowd']
shown=np.array([float(re.search(r'The crowd probability for Yes is (0\.\d+)',r['messages'][1]['content'])[1]) for r in g])
events=sorted(set(r['event_key'] for r in g))
groups=[sorted([i for i,r in enumerate(g) if r['event_key']==e],key=lambda i:g[i]['as_of_utc']) for e in events]
assert len(groups)==101 and sum(map(len,groups))==499
f=[g[a[0]]['family'] for a in groups]
assert all(len({g[i]['family'] for i in a})==1 for a in groups)
w,ix=clusters(f)
n=np.bincount(ix)
rng=np.random.default_rng(35)
random=np.column_stack([rng.choice(a,size=10000) for a in groups])
for m in ['student','codex','base']:
    d=(q-y)**2-(p[m]-y)**2
    for name,idx in [('first',[a[0] for a in groups]),('last',[a[-1] for a in groups]),('random',random[0])]:
        x=d[idx]
        sums=np.bincount(ix,weights=x)
        print(m,name,'positive/zero/negative movements against exact then displayed',*[[(z>0).sum().item(),(z==0).sum().item(),(z<0).sum().item()] for z in [(p[m]-q)[idx],(p[m]-shown)[idx]]])
        for label,sizes,total in [('event',n,sums),('family',np.ones(len(n)),sums/n)]:
            print(label,*[f'{v:+.6f}' for v in [total.sum()/sizes.sum(),*np.quantile((w@total)/(w@sizes),[.025,.975])]])
    for name,weights in [('event',np.ones(len(groups))),('family',1/n[ix])]:
        draws=d[random]@weights/weights.sum()
        print(m,name,'10k selection mean, quantiles, fraction positive',np.round([draws.mean(),*np.quantile(draws,[.025,.975]),(draws>0).mean()],6))
