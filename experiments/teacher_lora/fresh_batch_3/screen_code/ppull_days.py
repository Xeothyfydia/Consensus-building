# Batch 3: all closed Polymarket events with volume >= 10k by end date, one day at a time (no tag filter), 2026-05-25 to 2026-12-15.
import json,subprocess,time,datetime as dt,os
def get(u):
    for i in range(6):
        r=subprocess.run(['curl','-s','-m','60','-A','Mozilla/5.0','-w','\n%{http_code}',u],capture_output=True,text=True)
        body,_,code=r.stdout.rpartition('\n')
        if code=='200': return json.loads(body)
        if code=='422': return None
        time.sleep(3*(i+1))
    return None
import re,sys
sys.path.insert(0,'.')
from aliases import NOISE2
NOISE=re.compile(r'(\bvs\.?\b|Up or Down|Bitcoin|Ethereum|Solana|XRP|crypto|token|\bprice\b|tweets?|temperature|°|O/U|Spread|NFL|NBA|NHL|MLB|UFC|F1|Premier League|Champions League|World Cup|Open\b|Grand Slam|Super Bowl|Stanley Cup|Finals|playoffs|MVP|draft|play for|LoL|Worlds 2026|Counter-Strike|Dota|Valorant|say |mention|stock|S&P|Nasdaq|market cap|largest company|FDV|airdrop|launch a token|close above|close below|hit \$)',re.I)
MK=('id','question','conditionId','outcomes','outcomePrices','clobTokenIds','closedTime','startDate','createdAt','acceptingOrdersTimestamp','umaResolutionStatus','volumeNum','volume','description','groupItemTitle','endDate')
EK=('id','slug','title','endDate','startDate','tags')
def slim(e): 
    x={k:e.get(k) for k in EK}; x['markets']=[{k:m.get(k) for k in MK} for m in e.get('markets',[])]; x['tags']=[t.get('slug') for t in (e.get('tags') or []) if isinstance(t,dict)]; return x
nskip=0
ev={}; d=dt.date(2026,5,25); capped=[]
while d<=dt.date(2026,12,15):
    for h0,h1 in ((0,12),(12,24)):
        a=dt.datetime(d.year,d.month,d.day,tzinfo=dt.timezone.utc)+dt.timedelta(hours=h0); b=a+dt.timedelta(hours=h1-h0)
        off=0
        while True:
            x=get(f"https://gamma-api.polymarket.com/events?closed=true&limit=50&offset={off}&end_date_min={a.isoformat().replace('+00:00','Z')}&end_date_max={b.isoformat().replace('+00:00','Z')}&volume_min=10000")
            if not x: 
                if off>=2000: capped.append(str(a))
                break
            for e in x:
                if NOISE.search(e.get('title','')) or NOISE2.search(e.get('title','')): nskip+=1; continue
                ev.setdefault(e['id'],slim(e))
            if len(x)<50: break
            off+=50
    print(d,len(ev),nskip,flush=True); d+=dt.timedelta(days=1)
json.dump(list(ev.values()),open('pm_events_days.json','w')); print('DONE',len(ev),'capped',capped,flush=True)
