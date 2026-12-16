import sys
sys.path.insert(0,"../new_events")
from inventory import *
import queue
import concurrent.futures
sys.path.insert(0,str(R))
import screen as s
s.root=Path.cwd()
Path('candles').mkdir(exist_ok=True)
series=['KXAAAGASMAXFL','KXAAAGASMAXNY']
ms=[{k:m[k] for k in ('ticker','event_ticker','title','open_time','close_time','rules_primary')} for ss in series for p in sorted((R/'meta').glob(ss+'_*.gz')) for m in json.load(gzip.open(p)) if m["event_ticker"].endswith("-26DEC31")]
with concurrent.futures.ThreadPoolExecutor(8) as ex:
 for m,v in zip(ms,ex.map(s.score,ms)):
  if v:
   print(v['event_key'],[c['as_of_utc'][:10] for c in v['checkpoints']],flush=True)
   Path(v['event_key'][7:]+'.json').write_text(json.dumps(v))
