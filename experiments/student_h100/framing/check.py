import run as m
from tempfile import TemporaryDirectory
r=m.prepare()
m.check_adapters()
assert m.digest(r)=='8c50d081d180de60a55ab9c2a89dfc1d4aacdcbce436e0a1a036e9f8bf354b3f'
for n,x in [('+0.03',.43),('-.03',.37),('0',.4),('+1',1),('-1',0),('3%',None),('2',None)]:
    assert m.parse('ADJUSTMENT: '+n,True,'D',.4)==x
assert m.parse('PROBABILITY: 0.6',False,'B',.5) is None
assert m.parse('PROBABILITY: 0.6',True,'B',.5)==.6
with TemporaryDirectory() as t:
    f=m.Path(t)/'batch.json'
    m.once(f,[1]);m.once(f,[1])
    try:m.once(f,[2])
    except AssertionError:pass
    else:raise AssertionError('tamper')
pred={a:{x['id']:dict(p=x['crowd'],cutoff=False) for x in r} for a in m.arms}
pred['fresh_D'][r[0]['id']]['p']=None
report=m.score(r,pred,{x['event']:0 for x in r})
assert report['common_valid']['n']==498 and report['BC_valid']['n']==499
assert report['crowd_fallback']['family']['gain95']['old_C_vs_B']==[0,0,0]
m.json.dumps(report,allow_nan=False)
print('CPU checks passed')
