import json
from decimal import Decimal
from pathlib import Path
import a40_e09h as h


def test_cohort():
    rows=h.prepare()
    assert len({r['id'] for r in rows})==82
    assert sum(len(g)*3 for g in h.batches(rows))==h.TOTAL
    assert sum(r['sources'][0]==r['sources'][1] for r in rows)==32
    for r in rows:
        a,b,c=[r['variants'][arm][1]['content'] for arm in h.ARMS]
        assert len({t.split('The crowd probability for Yes is ')[-1] for t in (a,b,c)})==1
        assert r['published'][0]<r['published'][1]
        for x in r['values']:
            assert Decimal(x['current'])-Decimal(x['previous'])==Decimal(x['change'])
            c=c.replace(f" (change {x['change']} {x['unit']})",'',1)
        assert b==c and a!=b
    assert h.latest('- test (published 2026-01-01T00:00:00Z, link)',h.stamp('2026-01-01T00:00:00Z')) is None
    print('Verified',len(rows),'checkpoints and',sum(len(r['values']) for r in rows),'deltas')


def test_score():
    rows=[dict(id=i,family='a' if i<2 else 'b',event=i,crowd=.5) for i in range(3)]
    pred={(i,arm):p for i in range(3) for arm,p in zip(h.ARMS,[None,int(i==2),0])}
    s=h.score(rows,pred,{i:0 for i in range(3)})
    assert s['family']['gain95']['delta_vs_aligned'][0]==.5
    assert s['checkpoint']['gain95']['delta_vs_aligned'][0]==1/3
    assert s['checkpoint']['brier']['raw']==.25
    json.dumps(s,allow_nan=False)


if __name__=='__main__':
    test_cohort()
    test_score()
    for cell in json.loads((Path(__file__).resolve().parents[2]/'notebooks/e09h_a40.ipynb').read_text())['cells']:
        if cell['cell_type']=='code':
            compile(''.join(cell['source']),'cell','exec')
