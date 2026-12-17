from experiment import *
_,groups=prepare()
for s,rows in groups.items():
    dummy={r['checkpoint_id']:dict(id=r['checkpoint_id'],answer='PROBABILITY: '+str(r['crowd_probability']),
        probability=r['crowd_probability'],cutoff=False) for r in rows}
    a=score(s,rows,dict(base=dummy,student=dummy))
    print(s,a['family']['brier'],a['checkpoint']['brier'])
    assert round(a['family']['brier']['student2'],6)==dict(validation=.124195,test=.205451)[s]
    assert round(a['checkpoint']['brier']['student2'],6)==dict(validation=.161187,test=.235756)[s]
    assert a['family']['student4_gain95']['crowd']==[0,0,0]
    first=next(iter(dummy.values()))
    first.update(answer='',probability=None,cutoff=True)
    b=score(s,rows,dict(base=dummy,student=dummy))
    assert b['family']==a['family'] and b['behavior']['student4']['parsed']==len(rows)-1
print('2B baselines, zero-gain and fallback checks passed')
