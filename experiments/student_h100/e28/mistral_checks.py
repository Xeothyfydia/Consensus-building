"""Run from this directory after freezing E28_Mistral.json."""
import sys
from collections import Counter
sys.argv=['score_mistral.py','E28_Mistral.json']
import score_mistral as m
import numpy as np
blind={r['case']:r for r in map(m.json.loads,open('E28_blind.jsonl'))}
wins=np.sign(m.d.round(8))
print('student wins/ties/losses',*[sum(wins==v) for v in (1,0,-1)])
raw=[]
lengths=[]
for k in m.ids:
    s=m.key['key'][k]['student']
    sides='AB' if s=='B' else 'BA'
    lengths.append([len(blind[k][side].split()) for side in sides])
    assert set(m.payload['ratings'][k])=={'AB','BA'}
    for o,r in m.payload['ratings'][k].items():
        raw.append([[np.nan if a=='X' else float(a)*50 for a in r['AB'[o.index(t)]]] for t in sides])
print('missing or truncated notes',sum(not r['note'] or r['cutoff'] for pair in m.payload['ratings'].values() for r in pair.values()))
print('score strings',Counter(r[t] for p in m.payload['ratings'].values() for r in p.values() for t in 'AB').most_common(4))
print('Descriptive means across applicable presentations, 0-100')
for name,vals in zip('grounding numbers contract logic adjustment consistency uncertainty'.split(),np.array(raw).transpose(2,0,1)):
    print(name,np.isfinite(vals[:,0]).sum(),*np.nanmean(vals,axis=0).round(2))
a,b=np.array(lengths).T
print('Median answer words base/student',np.median(a),np.median(b))
for label,mask in [('student shorter',a>b),('equal',a==b),('student longer',a<b)]:
    if mask.any():print(label,mask.sum(),round(m.d[mask].mean(),3))
