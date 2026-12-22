import study as s
from precision import QUOTE
for a in s.SEEDS:
    examples,rows,report=s.data(a)
    assert len(examples)==2061 and len(rows)==499
    assert all(len(QUOTE.findall(r['messages'][1]['content']))==2 for r in rows)
    if a=='e39':
        assert all(y.startswith('ADJUSTMENT: ') for x,y in examples)
assert s.decode('ADJUSTMENT: -0.02',False,0.12345)==0.10345
assert s.decode('ADJUSTMENT: +0',False,0.99999)==0.99999
for txt in ['ADJUSTMENT: 0.1','ADJUSTMENT: +0.2','ADJUSTMENT: -1','PROBABILITY: 0.2']:
    assert s.decode(txt,False,0.91) is None
assert s.decode('ADJUSTMENT: +0',True,0.3) is None
crowd={r['checkpoint_id']:r['crowd_probability'] for r in rows}
missing=crowd.copy()
missing[rows[0]['checkpoint_id']]=None
g=s.compare(rows,crowd,missing,'rationale','probability')['all']
assert g['parsed']==498
for mode in ['checkpoint','family']:
    assert g['crowd_fallback'][mode]['gain95']['rationale']==[0,0,0]
print('Inputs, delta round trip, invalid outputs, fallback and paired scoring passed')
