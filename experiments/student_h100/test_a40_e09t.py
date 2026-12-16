import a40_e09t as study
def test_controls():
    rows=study.prepare()
    assert len(rows)==324 and sum(r['repeated'] for r in rows)==221
    pred={}
    for r in rows:
        a,b=r['variants'].values()
        flag='unchanged' if r['repeated'] else 'changed'
        assert a[1]['content'].replace(': unspecified. This comparison',f': {flag}. This comparison')==b[1]['content']
        for arm in ('full','neutral','flag'):
            pred[r['id'],arm]=r['crowd']
    scores=study.score(rows,pred,{r['event']:0 for r in rows})
    for mode in ('family','checkpoint'):
        assert scores[mode]['gain95']['flag_vs_neutral']==[0,0,0]
    print('Verified 324 matched prompt pairs and synthetic zero-effect control.')
if __name__=='__main__':
    test_controls()
