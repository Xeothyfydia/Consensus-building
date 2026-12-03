import json,urllib.request,time,datetime as dt,os
H={'User-Agent':'ConsensusBuildingResearch/1.0','Accept':'application/json'}
def get(u):
    for i in range(30):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60))
        except urllib.error.HTTPError as e:
            if e.code in (429,500,502,503,504): time.sleep(min(60,3*(i+1))); continue
            raise
        except Exception: time.sleep(10)
    raise RuntimeError('gave up')
SKIP={'Sports','Crypto','Climate and Weather'}
lo=int(dt.datetime(2026,6,1,tzinfo=dt.timezone.utc).timestamp())
st=json.load(open('kstate.json')) if os.path.exists('kstate.json') else {'cursor':'','n':0,'pages':0}
f=open('kalshi_events.jsonl','a')
while True:
    d=get(f"https://api.elections.kalshi.com/trade-api/v2/events?status=settled&limit=200&with_nested_markets=true&min_close_ts={lo}&cursor={st['cursor']}")
    ev=d.get('events',[])
    for x in ev:
        if x.get('category') in SKIP: continue
        f.write(json.dumps(x)+'\n')
    f.flush(); st['cursor']=d.get('cursor') or ''; st['n']+=len(ev); st['pages']+=1
    json.dump(st,open('kstate.json','w'))
    print(st['pages'],st['n'],flush=True)
    if not st['cursor'] or not ev: print('DONE',flush=True); break
    time.sleep(1.5)
