import balance as b
from collections import Counter
import json
for arm in b.ARMS:
    examples,rows,report,plan=b.inputs(arm)
    kept,_=b.cohort()
    control,_,_=b.paired.build()
    lookup=dict(zip([r['checkpoint_id'] for r in kept],control,strict=True))
    assert examples==[lookup[k] for k in plan['ids']]
    assert len(rows)==499 and len(examples)==2061
    assert len(plan['counts'])==184
    assert len(set(plan['ids']))=={'equal':1047,'sqrt':1244}[arm]
    assert plan['ids']==[kept[i]['checkpoint_id'] for i in b.sample(kept,arm)[0]]
    crowd={r['checkpoint_id']:r['crowd_probability'] for r in rows}
    null=b.score(rows,crowd,crowd)
    for group in null.values():
        for mode in ('family','checkpoint'):
            assert group['complete_only'][mode]['gain95']['precision_control']==[0,0,0]
    missing=dict(crowd)
    missing[rows[0]['checkpoint_id']]=None
    scored=b.score(rows,crowd,missing)['all']
    assert scored['balanced_parsed']==498 and scored['crowd_fallback']==null['all']['crowd_fallback']
print('E13 CPU checks passed')
