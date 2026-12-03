# Second worker: same sweep in reverse ticker order; stops where it meets worker 1.
# Batch 3: settled Kalshi events per series (kept categories), closes from 2026-06-01. Event-level data only.
import json,time,os,hashlib,subprocess,datetime as dt,re
K='https://api.elections.kalshi.com/trade-api/v2'
def get(u,slp=0.9):
    f='kcache/'+hashlib.md5(u.encode()).hexdigest()
    if os.path.exists(f): return json.load(open(f))
    for i in range(40):
        r=subprocess.run(['curl','-s','-m','60','-w','\n%{http_code}','-H','Accept: application/json','-A','ConsensusBuildingResearch/1.0',u],capture_output=True,text=True)
        body,_,code=r.stdout.rpartition('\n')
        if code=='200':
            d=json.loads(body); json.dump(d,open(f,'w')); time.sleep(slp); return d
        if code in ('400','404'): return None
        time.sleep(min(60,3*(i+1)))
    raise RuntimeError('gave up '+u)
lo=int(dt.datetime(2026,6,1,tzinfo=dt.timezone.utc).timestamp())
DROP={'Financials','Climate and Weather','Sports','Crypto','Commodities','Mentions'}
ser=[x for x in json.load(open('../fb2/series_keep.json')) if x.get('category') not in DROP]
done=set()
if os.path.exists('ksweep2_done.txt'): done=set(open('ksweep2_done.txt').read().split())
out=open('ksweep2_events.jsonl','a'); dl=open('ksweep2_done.txt','a')
for i,s in enumerate(sorted(ser,key=lambda x:x['ticker'],reverse=True)):
    t=s['ticker']
    if t in done: continue
    if t in set(open('ksweep_done.txt').read().split()): print('MET worker 1 at',t,flush=True); break
    cur=''; n=0
    while True:
        d=get(f"{K}/events?series_ticker={t}&status=settled&limit=200&with_nested_markets=true&min_close_ts={lo}&cursor={cur}")
        if not d: break
        for e in d.get('events',[]): out.write(json.dumps(e)+'\n'); n+=1
        cur=d.get('cursor') or ''
        if not cur or not d.get('events'): break
    out.flush(); dl.write(t+'\n'); dl.flush()
    print(i,len(ser),t,n,flush=True)
print('DONE',flush=True)
