"""Run from e29 with two independent exported JSON paths."""
import json,sys,re
import numpy as np

def read(path):
    with open(path) as f:return json.load(f)

def analyze(a,b):
    lookup=read('lookup.json')
    key=read('../e28/E28_key.json')['key']
    assert set(a)==set(b)==set(lookup) and len(a)==48
    codex={}
    for part in ['pilot','remaining']:
        codex.update(read('../e28/E28_Codex_'+part+'.json')['ratings'])
    families=[]
    data=[]
    for h,(case,swap) in lookup.items():
        families.append(key[case]['family'])
        sides='AB' if key[case]['student']=='B' else 'BA'
        current=sides[::-1] if swap else sides
        row=[]
        for scores,order in [(a[h],current),(b[h],current),(codex[case],sides)]:
            assert all(re.fullmatch('[012][012X][012]{5}',scores[s]) for s in order)
            assert (scores['A'][1]=='X')==(scores['B'][1]=='X')
            row.append([[float(n) if n!='X' else np.nan for n in scores[s]] for s in order])
        data.append(row)
    z=np.array(data)
    _,ix=np.unique(families,return_inverse=True)
    w=np.random.default_rng(42).multinomial(33,np.ones(33)/33,10000)
    for i,name in enumerate('grounding numbers contract logic adjustment consistency uncertainty overall'.split()):
        x=z[:,:,:,i] if i<7 else np.nanmean(z,axis=3)*50
        print(name)
        if i<7:
            for l,r in [(0,1),(0,2),(1,2)]:
                u,v=x[:,l].flatten(),x[:,r].flatten()
                ok=np.isfinite(u+v)
                u,v=u[ok],v[ok]
                if len(u):
                    exp=np.mean(abs(u[:,None]-v))
                    print('linear kappa',l,r,len(u),1-np.mean(abs(u-v))/exp if exp else None)
        d=x[:,:,1]-x[:,:,0]
        for ident,t in enumerate([*d.T,np.mean(d[:,:2],axis=1)]):
            ok=np.isfinite(t)
            if not ok.any(): continue
            counts=w@np.bincount(ix[ok],minlength=33)
            nums=w@np.bincount(ix[ok],weights=t[ok],minlength=33)
            print('student minus base',ident,ok.sum(),t[ok].mean(),np.quantile(nums[counts>0]/counts[counts>0],[.025,.975]))
if __name__=='__main__':
    assert len(sys.argv)==3
    analyze(read(sys.argv[1]),read(sys.argv[2]))
