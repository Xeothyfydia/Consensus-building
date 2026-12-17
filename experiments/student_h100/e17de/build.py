"""Optional rebuild using the clean research/test-verification-v2 checkout as argument."""
import sys,json,hashlib,gzip
from pathlib import Path
from collections import Counter
base=Path(sys.argv[1]).resolve()/'research/test_enrichment'
assert hashlib.sha256((base/'blind.py').read_bytes()).hexdigest()=='1e3359a189c37ae679fb5de1b616723f7bf410e5b20d7005c66426e3966ffd45'
sys.path.insert(0,str(base))
import blind
d=Path(__file__).resolve().parent
locked=json.loads(gzip.decompress((d.parent/'weekend/blind.json.gz').read_bytes()))
it=blind.prepare()
extra={}
counts=Counter()
for expected in locked:
    r=next(it)
    assert r==expected
    scope=it.gi_frame.f_locals
    block=scope['block']
    counts[r['cohort'],r['route'],bool(block)]+=1
    if r['route']=='removed' and block:
        assert scope['render']('[No data supplied.]')==r['messages']
        extra[r['id']]=block
assert next(it,None) is None
data=gzip.compress(json.dumps(extra,ensure_ascii=False,sort_keys=True).encode(),mtime=0)
f=d/'repeated.json.gz'
if f.exists():assert gzip.decompress(f.read_bytes())==gzip.decompress(data)
else:f.write_bytes(data)
print(counts,len(extra),blind.digest(extra))
