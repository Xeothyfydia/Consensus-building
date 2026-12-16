import re
import a40_e09u as study

def test_controls():
    rows=study.prepare()
    assert len(rows)==324 and sum(r['repeated'] for r in rows)==221
    pred={}
    pattern=r' \[Whole days since publication at the forecast cutoff: (\d+|unspecified)\]'
    for r,original in zip(rows,study.old.prepare(),strict=True):
        assert r['id']==original['id']
        system,user=original['variants']['A']
        for arm,(s,u) in r['variants'].items():
            assert system==s and re.sub(pattern,'',u['content'])==user['content']
            values=re.findall(pattern,u['content'])
            assert values==[str(x) if arm=='age' else 'unspecified' for x in r['ages_days']]
        for arm in ('full','neutral','age'):
            pred[r['id'],arm]=r['crowd']
    scores=study.score(rows,pred,{r['event']:0 for r in rows})
    for mode in ('family','checkpoint'):
        assert scores[mode]['gain95']['age_vs_neutral']==[0,0,0]
    sample={'content':'HARD NUMBERS\n- a (published 2026-01-01T00:00:00Z, x)\n- b (published 2026-01-01T00:00:01Z, y)'}
    stamp=study.old.stamp
    assert study.variants({},sample,stamp('2026-01-02T00:00:00Z'))[1]==[1,0]
    try:
        study.variants({},sample,stamp('2026-01-01T00:00:01Z'))
    except ValueError:
        pass
    else:
        raise AssertionError('Accepted a simultaneous publication')
    ages=[d for r in rows for d in r['ages_days']]
    print('Verified 324 pairs, publication labels:',len(ages),'range:',min(ages),max(ages))
if __name__=='__main__':
    test_controls()
