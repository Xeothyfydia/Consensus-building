# Batch 3 Kalshi market-level pool: settled binary markets, all settled in window, event volume >= 10k (floor20 marks >= 20k), no used key.
import json,collections,datetime as dt
P=lambda s: dt.datetime.fromisoformat(s.replace('Z','+00:00'))
lo=dt.datetime(2026,6,1,tzinfo=dt.timezone.utc); hi=dt.datetime(2026,12,1,23,59,tzinfo=dt.timezone.utc)
UK=set(json.load(open('used3.json'))['keys'])
pool=json.load(open('k3_event_pool.json')); arch=json.load(open('k3_arch_markets.json'))
nested={}
for fn in ('ksweep_events.jsonl','ksweep2_events.jsonl','ksweep3_events.jsonl','ksweep4_events.jsonl','ksweep5_events.jsonl'):
    try:
        for l in open(fn):
            x=json.loads(l)
            if x.get('markets'): nested[x['event_ticker']]=x['markets']
    except FileNotFoundError: pass
R=collections.Counter(); rows=[]
for p in pool:
    e=p['event_ticker']; ms=nested.get(e) if p['has_markets'] else arch.get(e)
    if ms is None: R['markets_not_fetched_yet']+=1; continue
    ms=[m for m in ms if m.get('result') in ('yes','no') and m.get('settlement_ts')]
    if not ms: R['no_binary_settled_market']+=1; continue
    if not all(lo<=P(m['settlement_ts'])<=hi for m in ms): R['settled_outside_window']+=1; continue
    v=sum(float(m.get('volume_fp') or m.get('volume') or 0) for m in ms)
    if v<10000: R['volume_below_10000']+=1; continue
    if any('kalshi:'+m['ticker'] in UK for m in ms): R['used_event_key']+=1; continue
    rows.append(dict(p,vol=round(v),floor20=v>=20000,n=len(ms),archived=not p['has_markets']))
json.dump(rows,open('k3_pool.json','w'),indent=0); json.dump(R,open('k3_pool_reasons.json','w'))
print(len(rows),sum(r['floor20'] for r in rows),R.most_common())
