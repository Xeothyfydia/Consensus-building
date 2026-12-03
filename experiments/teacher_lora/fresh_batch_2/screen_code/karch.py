import json,urllib.request,time,os,hashlib,sys
sys.path.insert(0,'.')
from k_arch_families import A
H={'User-Agent':'ConsensusBuildingResearch/1.0','Accept':'application/json'}
os.makedirs('kcache',exist_ok=True)
def get(u):
    f='kcache/'+hashlib.md5(u.encode()).hexdigest()
    if os.path.exists(f): return json.load(open(f))
    for i in range(40):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60)); json.dump(d,open(f,'w')); time.sleep(1.5); return d
        except urllib.error.HTTPError as e:
            if e.code in (429,500,502,503,504): time.sleep(min(60,4*(i+1))); continue
            raise
        except Exception: time.sleep(10)
    raise RuntimeError('gave up')
evs={}
for l in open('kalshi_events.jsonl'):
    x=json.loads(l)
    if 'markets' not in x and x['series_ticker'] in A: evs[x['event_ticker']]=x
print(len(evs),flush=True)
out=[]
for i,(et,x) in enumerate(sorted(evs.items())):
    d=get(f"https://api.elections.kalshi.com/trade-api/v2/historical/markets?event_ticker={et}&limit=200")
    x=dict(x); x['markets']=d.get('markets',[]); out.append(x)
    print(i,et,len(x['markets']),flush=True)
with open('kalshi_arch_events.jsonl','w') as f:
    for x in out: f.write(json.dumps(x)+'\n')
