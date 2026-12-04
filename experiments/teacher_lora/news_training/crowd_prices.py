# Produced crowd_prices.jsonl in this folder (2026-12-03), as run, unchanged except for this header.
# Usage: python3 crowd_prices.py price_requests.jsonl official_labels.jsonl crowd_prices.jsonl
#   (second argument orders those event_keys first; pass - for file order). Caches API responses in ./cache/
#   and resumes from an existing output file. The 11 follow-up priority rows were run separately with a
#   filtered request file and merged; the committed file lists the 112, then those 11, then the rest.
# Crowd Yes price at snapshot_utc for each request. Prices only: no result/settlement fields are read into the output.
import json,sys,os,time,hashlib,subprocess,datetime as dt
UTC=dt.timezone.utc
REQ,ORDER,OUT=sys.argv[1],sys.argv[2],sys.argv[3]
os.makedirs('cache',exist_ok=True)
K='https://api.elections.kalshi.com/trade-api/v2'
def get(u,slp=0.8):
    f='cache/'+hashlib.md5(u.encode()).hexdigest()
    if os.path.exists(f): return json.load(open(f))
    for i in range(30):
        r=subprocess.run(['curl','-s','-w','\n%{http_code}','-H','Accept: application/json','-A','ConsensusBuildingResearch/1.0',u],capture_output=True,text=True)
        body,_,code=r.stdout.rpartition('\n')
        if code=='200':
            d=json.loads(body); json.dump(d,open(f,'w')); time.sleep(slp); return d
        if code=='404': json.dump(None,open(f,'w')); return None
        time.sleep(min(60,3*(i+1)))
    raise RuntimeError('gave up '+u)
P=lambda s: dt.datetime.fromisoformat(s.replace('Z','+00:00'))
iso=lambda t: dt.datetime.fromtimestamp(t,UTC).isoformat()
def num(o,k):
    if not isinstance(o,dict): return None
    v=o.get(k+'_dollars') if o.get(k+'_dollars') is not None else o.get(k)
    try: return float(v)
    except (TypeError,ValueError): return None
def kalshi(tk,snap):
    s=int(snap.timestamp())
    m=get(f'{K}/markets/{tk}'); m=(m or {}).get('market')
    arch=False
    if not m:
        m=get(f'{K}/historical/markets/{tk}'); m=(m or {}).get('market',m); arch=True
    if not m: return None,None,None,'market not found on Kalshi'
    if P(m['open_time'])>snap: return None,None,None,'market not open yet at snapshot'
    if m.get('close_time') and P(m['close_time'])<=snap: return None,None,None,'market closed before snapshot'
    mids,trades=[],[]
    for w in range(4):
        e=s-w*7*86400; b=e-7*86400
        cs=[]
        if not arch:
            d=get(f'{K}/markets/candlesticks?market_tickers={tk}&start_ts={b}&end_ts={e}&period_interval=60')
            for x in (d or {}).get('markets',[]): cs+=x.get('candlesticks',[])
        if arch or not cs:
            d=get(f'{K}/historical/markets/{tk}/candlesticks?start_ts={b}&end_ts={e}&period_interval=60')
            cs+=(d or {}).get('candlesticks',[])
        for k in cs:
            t=k['end_period_ts']
            if t>s: continue
            bid,ask=num(k.get('yes_bid'),'close'),num(k.get('yes_ask'),'close')
            if bid is not None and ask is not None and bid>0 and ask<1 and ask>=bid: mids.append((t,(bid+ask)/2))
            pr=num(k.get('price'),'close')
            if pr is not None and pr>0: trades.append((t,pr))
        if mids: break
    if mids: t,p=max(mids); return p,t,'kalshi hourly candle: yes bid/ask midpoint (last two-sided candle at or before snapshot)',None
    if trades: t,p=max(trades); return p,t,'kalshi hourly candle: last trade price (no two-sided quote in prior 28 days)',None
    return None,None,None,'no two-sided quote or trade in the 28 days before snapshot'
def poly(cid,snap):
    s=int(snap.timestamp())
    d=get(f'https://gamma-api.polymarket.com/markets?condition_ids={cid}&closed=true') or []
    if not d: d=get(f'https://gamma-api.polymarket.com/markets?condition_ids={cid}') or []
    if not d: return None,None,None,'market not found on Polymarket'
    m=d[0]; outs=json.loads(m['outcomes']); toks=json.loads(m['clobTokenIds'])
    if 'Yes' not in outs: return None,None,None,'market has no Yes outcome'
    tok=toks[outs.index('Yes')]
    op=m.get('acceptingOrdersTimestamp') or m.get('startDate') or m.get('createdAt')
    if op and P(op)>snap: return None,None,None,'market not open yet at snapshot'
    for w in range(4):
        e=s-w*7*86400
        h=(get(f'https://clob.polymarket.com/prices-history?market={tok}&startTs={e-7*86400}&endTs={e}&fidelity=60',0.3) or {}).get('history',[])
        h=[(r['t'],r['p']) for r in h if r['t']<=s]
        if h: t,p=max(h); return p,t,'polymarket CLOB prices-history: last Yes price point at or before snapshot (fidelity 60 min)',None
    return None,None,None,'no Polymarket price point in the 28 days before snapshot'
req=[json.loads(l) for l in open(REQ)]
first=[json.loads(l)['event_key'] for l in open(ORDER)] if ORDER!='-' else []
rank={k:i for i,k in enumerate(first)}
req.sort(key=lambda r:rank.get(r['event_key'],10**6))
done={}
if os.path.exists(OUT):
    for l in open(OUT): x=json.loads(l); done[(x['event_key'],x['snapshot_utc'])]=x
with open(OUT,'a') as f:
    for r in req:
        key=(r['event_key'],r['snapshot_utc'])
        if key in done: continue
        src,mid=r['event_key'].split(':',1); snap=P(r['snapshot_utc'])
        try: p,t,meth,why=(kalshi if src=='kalshi' else poly)(mid,snap)
        except Exception as ex: p,t,meth,why=None,None,None,'error: '+str(ex)[:200]
        row=dict(event_key=r['event_key'],snapshot_utc=r['snapshot_utc'],crowd_probability=None if p is None else round(p,4),
                 price_observed_at_utc=None if t is None else iso(t),method=meth)
        if p is None: row['reason']=why
        f.write(json.dumps(row)+'\n'); f.flush(); done[key]=row
        print(len(done),r['event_key'][:60],row['crowd_probability'],row.get('reason',''),flush=True)
