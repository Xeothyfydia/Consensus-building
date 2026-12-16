"""Use dummy outputs and dummy outcomes exclusively."""
import tempfile
import e17 as e
rows=e.inputs()
with tempfile.TemporaryDirectory() as tmp:
    e.OUT=e.Path(tmp)
    e.once(e.OUT/'manifest.json',{})
    for a in ('old','fresh'):
        e.once(e.OUT/f'{a}.json',[dict(id=r['id'],answer='',p=None,cutoff=True) for r in rows])
    files,pred=e.freeze(rows)
    assert pred==e.freeze(rows)[1]
    y={r['id'].rsplit('@',1)[0]:0 for r in rows}
    result=e.score(rows,pred,y)
    for k,n,f in [('primary',149,34),('overlap',201,32)]:
        assert (result[k]['n'],result[k]['families'])==(n,f)
        for mode in ['family','checkpoint']:
            assert result[k][mode]['gain95']['old_R_vs_crowd']==[0,0,0]
    for t in pred['old'].values(): t.update(answer='PROBABILITY: 0',p=0.,cutoff=False)
    s=e.score(rows,pred,y)['primary']['family']
    assert s['gain95']['old_R_vs_crowd'][0]==s['brier']['crowd']>0
    assert s['gain95']['fresh_R_vs_old_R'][0]<0
    path=e.OUT/'old.json'
    path.chmod(0o644)
    path.write_text(path.read_text()+' ')
    try: e.freeze(rows)
    except AssertionError: pass
    else: raise RuntimeError('Mutation accepted')
print('Synthetic scoring, resume, fallback and tamper checks passed')
