"""Check all four arms and score a synthetic run without real labels."""
from pathlib import Path
import contextlib, hashlib, io, json, tempfile, zipfile
from unittest.mock import patch
import a40_e09i as h


def test_setup():
    rows=h.prepare()
    assert len(rows)==324 and len({r['family'] for r in rows[:103]})==13
    assert sum(len(g)*len(h.arms(g)) for g in h.batches(rows))==h.TOTAL
    data={r['checkpoint_id']:r for r in h.v.load_rows(h.v.DATA/'inputs.jsonl.gz','validation')}
    facts=h.f.e.old.facts
    for r in rows:
        x,y,z=[data[r[k]] for k in ('id','previous','donor')]
        assert x['event_key']==y['event_key']!=z['event_key']
        assert x['family']!=z['family'] and x['domain']!=z['domain']
        prior,current,donor=map(h.stamp,r['cutoffs'])
        assert donor<=prior<current and h.dated(facts(z),prior)
        assert all(2/3<=t<=1.5 for t in r['ratios'])
        variants=r['variants']
        assert (variants['B']==variants['D'])==r['repeated']
        common=set()
        for arm,block in zip(h.ARMS,['[None]',facts(y),facts(z),facts(x)]):
            txt=variants[arm][1]['content']
            head,tail=txt.split('Optional background:\n')
            extra,end=tail.split('\n\nCurrent evidence follows.\n')
            assert extra==block and facts(x) in end
            common.add((head,end))
        assert len(common)==1
    with tempfile.TemporaryDirectory() as t, patch.object(h,'OUT',Path(t)),patch.object(h,'prepare',return_value=rows),patch.object(h.v,'HERE',Path(t)),patch.object(h,'cohort',return_value=(rows,{})):
        h.v.save(h.OUT/'validation_labels_DO_NOT_PROMPT.json',{r['event']:0 for r in rows})
        h.v.save(h.OUT/'manifest.json',dict(prompts=h.digest(rows),adapter=h.HASHES,code=hashlib.sha256(Path(h.__file__).read_bytes()).hexdigest()))
        for n,g in enumerate(h.batches(rows)):
            for a in h.arms(g):
                p=dict(A=.5,B=.1,C=.9,D=.4)[a]
                h.v.save(h.path(n,a),[dict(id=r['id'],p=p,answer=f'PROBABILITY: {p}',cutoff=False) for r in g])
        with contextlib.redirect_stdout(io.StringIO()):
            h.report()
        with zipfile.ZipFile(h.OUT/'e09i.zip') as z:
            assert z.testzip() is None
            s=json.loads(z.read('scores.json'))
            assert abs(s['changed']['family']['gain95']['B_vs_C'][0]-.8)<1e-9
            assert s['repeated']['checkpoint']['gain95']['B_vs_D'][0]==0
            assert s['all']['parsed']==dict.fromkeys(h.ARMS,324)
    for cell in json.loads((Path(__file__).resolve().parents[2]/'notebooks/e09i_a40.ipynb').read_text())['cells']:
        if cell['cell_type']=='code':compile(''.join(cell['source']),'cell','exec')
    print('E09I verified',len(rows),'rows,',h.TOTAL,'generations, synthetic scores and ZIP')


if __name__=='__main__':
    test_setup()
