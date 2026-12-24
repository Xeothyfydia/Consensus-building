"""Combine the five frozen single-item forecast sets after the fact: for every subset, crowd + mean (or sum) of the
items' shifts, and crowd + mean shift over only the items that had data for that question."""
import json, itertools, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
import numpy as np
sys.path.insert(0,str(HERE.parent/'zero_shot_background'))
from zs_metrics import boot
names=['item1_market_behaviour','item2_linked_markets','item3_hard_numbers','item4_base_rates','item5_rules']
P={n:{json.loads(l)['id']:json.loads(l) for l in open(HERE/f'results/{n}_predictions.jsonl')} for n in names}
ids=sorted(P[names[0]])
base=P[names[0]]
def score(split, fn):
    s=[i for i in ids if base[i]['split']==split]
    y=np.array([base[i]['outcome'] for i in s],float); c=np.array([base[i]['crowd'] for i in s])
    f=np.array([fn(i) for i in s]); d=(f-y)**2-(c-y)**2
    b=boot(d,np.array([base[i]['family'] for i in s]))
    return ((f-y)**2).mean(), b
rows=[]
for k in range(1,6):
  for S in itertools.combinations(range(5),k):
    for mode in (['mean','sum','mean_has'] if k>1 else ['single','single_has']):
      def fn(i,S=S,mode=mode):
        sh=[P[names[j]][i]['item']-base[i]['crowd'] for j in S if not mode.endswith('has') or P[names[j]][i]['has_item']] or [0.0]
        v=base[i]['crowd']+(np.sum(sh) if mode=='sum' else np.mean(sh))
        return min(max(v,0.01),0.99)
      t,bt=score('test',fn); v,bv=score('validation',fn)
      rows.append(('+'.join(str(j+1) for j in S),mode,v,bv['diff'],t,bt['diff'],bt['ci95'],bt['share_better']))
print('crowd test 0.15344 val 0.15784')
for r in sorted(rows,key=lambda r:r[2]):
  print(f"{r[0]:10s} {r[1]:6s} val {r[2]:.5f} ({r[3]:+.4f}) | test {r[4]:.5f} ({r[5]:+.4f}) [{r[6][0]:+.4f},{r[6][1]:+.4f}] {r[7]:.0%}")
