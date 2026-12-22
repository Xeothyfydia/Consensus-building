import queue
import json,sys,concurrent.futures,datetime as dt
sys.path.insert(0,'/workspace/work/events-research')
from meta import get,base
def probe(a):
 s,endpoint=a
 url=base+endpoint+'?series_ticker='+s+'&limit=1000'
 for m in get(url).get('markets',[]):
  if '2026'<=m['close_time']<'2026-12-04' and (dt.datetime.fromisoformat(m['close_time'])-dt.datetime.fromisoformat(m['open_time'])).days>=42 and float(m.get('volume_fp') or 0)>0:
   print(json.dumps({k:m[k] for k in ('ticker','event_ticker','title','open_time','close_time','rules_primary')}),flush=True)
with concurrent.futures.ThreadPoolExecutor(8) as ex:list(ex.map(probe,[(s,e) for s in sys.argv[1:] for e in ('historical/markets','markets')]))
