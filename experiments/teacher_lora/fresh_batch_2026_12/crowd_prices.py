# Produced crowd_prices.jsonl in this folder (2026-12-02), as run, unchanged except for this header.
# Usage: python3 crowd_prices.py price_requests.md crowd_prices.jsonl
#   price_requests.md: the request table, rows "| <event_key> | <snapshot time UTC> |" (26 rows).
#   Also reads kalshi_events.json and pm_markets.json from the working directory: the Kalshi settled-event
#   pull (with nested markets) and Polymarket market metadata from the 2026-12-02 candidate screen. They
#   supply series tickers, rules text and CLOB token ids; those pulls are not committed.
# Method: Kalshi hourly candle yes bid/ask midpoint, last candle at or before the requested time
#   (7-day window, then 30-day); Polymarket CLOB prices-history last point at or before it (7-day windows, up to 5 weeks back).
#   Null when the market had no price by then. No outcome or settlement field is read into the output.
import json,re,sys,time,urllib.request,datetime as dt
H={'User-Agent':'ConsensusBuildingResearch/1.0','Accept':'application/json'}
def get(u):
    for i in range(10):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=40))
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(4*(i+1)); continue
            raise
    raise RuntimeError('rate limited: '+u)
ts=lambda s: int(dt.datetime.fromisoformat(s.replace('Z','')+'+00:00').timestamp())
iso=lambda t: dt.datetime.fromtimestamp(t,dt.timezone.utc).isoformat()
req=[(m.group(1),m.group(2)) for m in re.finditer(r'^\| ((?:kalshi|polymarket):\S+) \| (\S+) \|$',open(sys.argv[1]).read(),re.M)]
assert len(req)==26,len(req)
kev={}
for x in json.load(open('kalshi_events.json')):
    for m in x['markets']: kev[m['ticker']]=(x['series_ticker'],m)
pm={x['conditionId']:x for x in json.load(open('pm_markets.json'))}
out=[]
for key,when in req:
    src,mid=key.split(':',1); t=ts(when)
    p=obs=None
    if src=='kalshi':
        series,m=kev[mid]
        rules=(m.get('rules_primary') or '')+('\n\n'+m['rules_secondary'] if m.get('rules_secondary') else '')
        for back in (7,30):
            c=get(f"https://api.elections.kalshi.com/trade-api/v2/series/{series}/markets/{mid}/candlesticks?start_ts={t-back*86400}&end_ts={t}&period_interval=60")
            cs=[]
            for k in c.get('candlesticks',[]):
                try: cs.append((k['end_period_ts'],(float(k['yes_bid']['close_dollars'])+float(k['yes_ask']['close_dollars']))/2))
                except Exception: pass
            cs=[x for x in cs if x[0]<=t]
            if cs: obs,p=max(cs); break
            time.sleep(1)
        time.sleep(1)
    else:
        x=pm[mid]; rules=x['description']
        tok=json.loads(x['clobTokenIds'])[0]
        for w in range(5):
            e=t-w*7*86400
            h=[r for r in get(f"https://clob.polymarket.com/prices-history?market={tok}&startTs={e-7*86400}&endTs={e}&fidelity=60")['history'] if r['t']<=t]
            if h: obs,p=max((r['t'],r['p']) for r in h); break
    out.append(dict(event_key=key,crowd_probability=None if p is None else round(p,4),crowd_observed_at_utc=None if obs is None else iso(obs),rules_text=rules))
    print(key, out[-1]['crowd_probability'], out[-1]['crowd_observed_at_utc'], file=sys.stderr, flush=True)
with open(sys.argv[2],'w') as f:
    for r in out: f.write(json.dumps(r,ensure_ascii=False)+'\n')
