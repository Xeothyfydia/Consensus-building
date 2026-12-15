from source_dependence import *
import sys
base=Path('/tmp/source-workers')
items=list(packets())
assert sha(json.dumps([(r['checkpoint_id'],p) for r,p in items],sort_keys=True))=='1319eecc3d2b155fbd02353f741451159bcc1534901d40535d911ef203f065cf'
for i in range(6):
    for arm,letter in zip(ARMS,'ab'):
        folder=base/f'{i}{letter}'
        folder.mkdir(exist_ok=True,parents=True)
        (folder/'packet.json').write_text(json.dumps([p[arm] for _,p in items[i::6]],ensure_ascii=False,indent=2))
