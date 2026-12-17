"""Build probability-only references from the previous evaluation archives."""
import json, hashlib, subprocess, io, zipfile
from pathlib import Path
def get(ref,path):
    return subprocess.check_output(['git','show',ref+':experiments/student_h100/'+path])
val={}
for start in range(0,499,16):
    for row in json.loads(get('c426dc2f',f'reproducibility-v1/validation/student-{start}.json')):
        val[row['id']]=row['probability']
raw=get('8a2dce95','e17de/e17de.zip')
assert hashlib.sha256(raw).hexdigest()=='8cc2917cd25777be42bc2e5df4b50e75507b0386adc267f11cdd694c35a81584'
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    for name,h in json.loads(z.read('freeze.json')).items():
        assert hashlib.sha256(z.read(name)).hexdigest()==h
    test={r['id']:r['p'] for r in json.loads(z.read('E17D.json'))}
assert len(val)==499 and len(test)==350
Path(__file__).with_name('references.json').write_text(json.dumps(dict(validation=val,test=test),sort_keys=True))
