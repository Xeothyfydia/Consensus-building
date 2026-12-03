import json,re,collections,datetime as dt,sys
used=json.load(open('used.json')); UK=set(used['keys'])
KEEP={'Elections','Politics','Economics','Science and Technology','Companies','Entertainment','Health','AI','World','Transportation','Social'}
NOISE=re.compile(r'(today|tomorrow|this week|daily|per day|hourly|intraday|mention|say |says |tweet|post on X|Truth Social|YouTube|views|Spotify streams|box office opening|Rotten Tomatoes|temperature|gas price|diesel|price of|stock|S&P|Nasdaq|Dow|Bitcoin|ETH|vote percent|margin|combo|parlay|exact outcome|how many votes|seats will|seats in)',re.I)
lo=dt.datetime(2026,6,1,tzinfo=dt.timezone.utc); hi=dt.datetime(2026,12,1,23,59,tzinfo=dt.timezone.utc)
P=lambda s: dt.datetime.fromisoformat(s.replace('Z','+00:00'))
seen=set(); rows=[]; reasons=collections.Counter()
for l in open('kalshi_events.jsonl'):
    x=json.loads(l)
    if x['event_ticker'] in seen: continue
    seen.add(x['event_ticker'])
    ms=[m for m in x.get('markets',[]) if m.get('result') in ('yes','no')]
    if not ms: reasons['no_binary_settled_market']+=1; continue
    if x.get('category') not in KEEP: reasons['category_'+str(x.get('category'))]+=1; continue
    st=[P(m['settlement_ts']) for m in ms if m.get('settlement_ts')]
    if not st or not all(lo<=s<=hi for s in st): reasons['settled_outside_window']+=1; continue
    if NOISE.search(x['title']+' '+x.get('sub_title','')): reasons['noise_series']+=1; continue
    vol=sum(float(m.get('volume_fp') or 0) for m in ms)
    if vol<20000: reasons['volume_below_20000_contracts']+=1; continue
    if any('kalshi:'+m['ticker'] in UK for m in ms): reasons['used_event_key']+=1; continue
    rows.append(dict(event_ticker=x['event_ticker'],series=x['series_ticker'],category=x['category'],title=x['title'],sub=x.get('sub_title',''),vol=vol,n=len(ms)))
json.dump(rows,open('k_pool.json','w')); json.dump(reasons,open('k_reasons.json','w'))
print(len(seen),len(rows),reasons.most_common())
ser=collections.Counter(r['series'] for r in rows); print(len(ser),'series')
