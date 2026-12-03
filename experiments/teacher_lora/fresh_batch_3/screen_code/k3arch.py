# Fetch archived (historical) markets for archived events in the batch 3 event pool. Market data is cached; outcomes are never printed.
import json,sys,time,os,hashlib,subprocess
sys.path.insert(0,'.')
from ksweep_get import get
K='https://api.elections.kalshi.com/trade-api/v2'
pool=json.load(open('k3_event_pool.json'))
todo=[p for p in pool if not p['has_markets']]
out={}
if os.path.exists('k3_arch_markets.json'): out=json.load(open('k3_arch_markets.json'))
for i,p in enumerate(todo):
    e=p['event_ticker']
    if e in out: continue
    ms=[]; cur=''
    while True:
        d=get(f"{K}/historical/markets?event_ticker={e}&limit=200&cursor={cur}")
        if not d: break
        ms+=d.get('markets',[]); cur=d.get('cursor') or ''
        if not cur or not d.get('markets'): break
    out[e]=ms
    if i%50==0: json.dump(out,open('k3_arch_markets.json','w')); print(i,len(todo),flush=True)
json.dump(out,open('k3_arch_markets.json','w')); print('DONE',len(out),flush=True)
