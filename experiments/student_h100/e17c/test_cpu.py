import copy,json
import run
from run import D
_,rows,_=run.prepare()
old=json.loads((D/'old.json').read_text())
fresh=json.loads((D/'fresh.json').read_text())
for name,answers,brier,exact in [('old',old,.2067778263305322,105),('fresh',fresh,.20450217903711487,145)]:
    report=run.score(rows,answers)
    t=report['primary_all']
    assert (t['n'],t['families'])==(149,34)
    assert (report['overlap_all']['n'],report['overlap_all']['families'])==(201,32)
    assert abs(t['family']['brier']['e17c']-brier)<1e-12
    assert t['behavior']['e17c']['exact']==exact
    for g in report.values():
        for mode in ['family','checkpoint']:
            assert g[mode]['gain95'][name]==[0.,0.,0.]
            if name=='fresh':assert g[mode]['agreement_drop_vs_fresh95']==[0.,0.,0.]
bad=copy.deepcopy(old)
i=next(i for i,r in enumerate(rows) if r['cohort']=='primary')
bad[i].update(p=None,cutoff=True,answer='incomplete')
t=run.score(rows,bad)['primary_all']
assert t['behavior']['e17c']['parsed']==148 and 'agreement_drop_vs_fresh95' not in t['family']
bad[i]['p']=.5
try:run.verify(rows,bad)
except AssertionError:pass
else:raise AssertionError('Invalid answer accepted')
print('Both job 955 controls reproduced. Fallback and tamper tests passed.')
