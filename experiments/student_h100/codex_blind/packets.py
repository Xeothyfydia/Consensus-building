import gzip,json,re,collections
v=sorted([r for r in map(json.loads,gzip.open('../../teacher_cpu_preflight/inputs.jsonl.gz')) if r['split']=='validation'],key=lambda r:(r['family'],r['event_key'],r['as_of_utc']))
def clean(r):
    t=r['messages'][1]['content']
    pre,rest=re.split(r'\nAs of [^\n]+the crowd probability [^\n]+',t)
    rest=rest.split('The crowd probability for Yes')[0]
    extra='\n'.join(x for x in rest.splitlines() if not x.startswith(('The hard numbers below','Things that can make')))
    return pre.strip()+'\n'+extra.strip()
if __name__=='__main__':
    for i,r in enumerate(v):
        t=clean(r)
        assert 'crowd' not in t.lower()
        if not i or v[i-1]['event_key']!=r['event_key']: print(i,t.split('Question: ')[1].splitlines()[0][:90])

def predictions():
    out = []
    for line in open('judgments.txt'):
        start, *values = line.split()
        i = len(out)
        assert int(start) == i
        group = [r for r in v if r['event_key'] == v[i]['event_key']]
        assert group == v[i:i+len(values)] and len(group) == len(values)
        for r, value in zip(group, values):
            p = float(value)/100
            assert 0 <= p <= 1
            out.append(dict(id=r['checkpoint_id'], probability=p))
    assert len(out)==len(set(x['id'] for x in out))==499
    return out
