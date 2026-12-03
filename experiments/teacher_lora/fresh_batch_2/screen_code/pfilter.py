import json,re,collections,datetime as dt
used=json.load(open('used.json')); UK=set(used['keys'])
P=lambda s: dt.datetime.fromisoformat(s.replace('Z','+00:00').replace(' ','T').replace('+00:00:00','+00:00').replace('+00+','+').rstrip()) if s else None
def pt(s):
    s=s.replace(' ','T')
    if s.endswith('+00'): s+=':00'
    return dt.datetime.fromisoformat(s.replace('Z','+00:00'))
lo=dt.datetime(2026,6,1,tzinfo=dt.timezone.utc); hi=dt.datetime(2026,12,1,23,59,tzinfo=dt.timezone.utc)
NOISE=re.compile(r'(\bvs\.?\b|Up or Down|Bitcoin|Ethereum|Solana|XRP|crypto|token|\bprice\b|tweets?|temperature|°|O/U|Spread|NFL|NBA|NHL|MLB|UFC|F1|Premier League|Champions League|World Cup|Open\b|Grand Slam|Super Bowl|Stanley Cup|Finals|playoffs|MVP|draft|play for|LoL|Worlds 2026|Counter-Strike|Dota|Valorant|say |mention|stock|S&P|Nasdaq|market cap|largest company|FDV|airdrop|launch a token|close above|close below|hit \$)',re.I)
ev=json.load(open('pm_events.json')); rows=[]; R=collections.Counter()
for e in ev:
    ms=[m for m in e.get('markets',[]) if m.get('umaResolutionStatus')=='resolved' and m.get('closedTime') and m.get('clobTokenIds') and float(m.get('volumeNum') or m.get('volume') or 0)>=20000]
    if not ms: R['no_resolved_market_with_20k_volume']+=1; continue
    if NOISE.search(e['title']): R['noise_series']+=1; continue
    cl=[pt(m['closedTime']) for m in ms]
    if not all(lo<=c<=hi for c in cl): R['settled_outside_window']+=1; continue
    if any('polymarket:'+m['conditionId'] in UK for m in ms): R['used_event_key']+=1; continue
    rows.append(dict(event_id=e['id'],slug=e.get('slug'),title=e['title'],tags=e.get('_tags'),n=len(ms),vol=sum(float(m.get('volumeNum') or 0) for m in ms)))
json.dump(rows,open('p_pool.json','w')); json.dump(R,open('p_reasons.json','w'))
print(len(ev),len(rows),R.most_common())
