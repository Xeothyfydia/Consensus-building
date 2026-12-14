"""From this directory, with the archive commit available locally, build E28 inputs."""
import subprocess, gzip, json, random, secrets, hashlib, pathlib

def get(path):
    return subprocess.check_output(['git','show','c426dc2f1b2ef300f8caaddcdfc2255dce638725:experiments/'+path])

rows=[r for r in map(json.loads,gzip.decompress(get('teacher_cpu_preflight/inputs.jsonl.gz')).splitlines()) if r['split']=='validation']
assert len(rows)==len(set(r['checkpoint_id'] for r in rows))==499
answers={}
for model in ['base','student']:
    records=[r for i in range(0,499,16) for r in json.loads(get(f'student_h100/reproducibility-v1/validation/{model}-{i}.json'))]
    assert [r['id'] for r in records]==[r['checkpoint_id'] for r in rows]
    answers[model]=records
order=list(range(499))
random.Random(28).shuffle(order)
pilot=[]
families=set()
for domain in ['political','nonpolitical']:
    for i in order:
        r=rows[i]
        if r['domain']==domain and r['family'] not in families:
            pilot.append(i)
            families.add(r['family'])
            if len(pilot)%6==0: break
assert len(pilot)==12
blind=[]
key={}
for n,i in enumerate(pilot+[j for j in order if j not in pilot],1):
    r=rows[i]
    models=['base','student']
    secrets.SystemRandom().shuffle(models)
    case=f'R{n:03}'
    blind.append(dict(case=case,context=[m['content'] for m in r['messages']],**{side:answers[m][i]['answer'] for side,m in zip('AB',models)}))
    key[case]=dict(id=r['checkpoint_id'],family=r['family'],domain=r['domain'],evidence=r['evidence_class'],student='AB'[models.index('student')])
data=''.join(json.dumps(b,ensure_ascii=False)+'\n' for b in blind).encode()
pathlib.Path('E28_blind.jsonl').write_bytes(data)
pathlib.Path('E28_key.json').write_text(json.dumps(dict(sha256=hashlib.sha256(data).hexdigest(),key=key),indent=2))
print(len(data),len(set(k['family'] for k in key.values())),len(pilot))
