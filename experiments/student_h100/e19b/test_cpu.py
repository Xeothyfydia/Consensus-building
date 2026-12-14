"""Use archived job 784 forecasts in both slots for a zero-effect scoring test."""
import subprocess
import run
from run import v, json
def test_score():
    rows=v.load_rows(v.DATA/'inputs.jsonl.gz','validation')
    old={}
    for i in range(0,499,16):
        data=subprocess.check_output(['git','show',f'c426dc2f1b2ef300f8caaddcdfc2255dce638725:experiments/student_h100/reproducibility-v1/validation/student-{i}.json'])
        for x in json.loads(data):
            old[x['id']]=x['probability']
    report=run.score(rows,old,old)
    assert report['all']['parsed']==499
    for mode,b in [('checkpoint',.161187),('family',.124195)]:
        block=report['all']['crowd_fallback'][mode]
        assert abs(block['brier']['e19b']-b)<.00000051
        assert block['gain95']['precision_control']==[0,0,0]
    new=dict(old)
    new[rows[0]['checkpoint_id']]=None
    report=run.score(rows,old,new)
    assert report['all']['parsed']==498
    assert report['all']['complete_only']['checkpoint']['gain95']['precision_control']==[0,0,0]
    json.dumps(report,allow_nan=False)
    print('Verified archived Brier, zero-effect comparison and missing-response handling')
if __name__=='__main__':
    test_score()

def test_precision():
    from dataset import build, cohort, exact, QUOTE
    control,changed,report=build()
    assert report==json.loads((run.HERE/'verified.json').read_text())
    assert len(control)==len(changed)==2061
    assert sum(a[1]!=b[1] for a,b in zip(control,changed,strict=True))==172
    assert all(a[0]==b[0] for a,b in zip(control,changed,strict=True))
    kept,_=cohort()
    for r in kept+v.load_rows(v.DATA/'inputs.jsonl.gz','validation'):
        t=exact(r)
        assert t==exact(t)
        assert [float(x[1]) for x in QUOTE.findall(t['messages'][1]['content'])]==[r['crowd_probability']]*2
    print('Verified matched training pairs and 5120 full-precision fields')

if __name__=='__main__':
    test_precision()
