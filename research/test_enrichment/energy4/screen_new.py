import sys
sys.path.insert(0,"../new_events")
from inventory import *
import queue
import sys,concurrent.futures
sys.path.insert(0,str(R))
import screen as s
s.root=Path.cwd()
Path('candles').mkdir(exist_ok=True)
series=["KXESGDPQOQF"]
ms=[m for ss in series for m in markets().values() if m["event_ticker"].startswith(("KXESGDPQOQF")) and m["event_ticker"].split("-")[0]==ss]
with concurrent.futures.ThreadPoolExecutor(6) as ex:
 for m,v in zip(ms,ex.map(s.score,ms)):
  if v:
   print(v['event_key'],[c['as_of_utc'][:10] for c in v['checkpoints']],flush=True)
   Path(v['event_key'][7:]+'.json').write_text(json.dumps(v))
