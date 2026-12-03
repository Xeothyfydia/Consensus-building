# Same filter applied to events found only by the day-by-day (untagged) pull.
# Batch 3 Polymarket pool: batch 2 filter, market volume floor 10k (floor20 flag marks events that also pass 20k), used3 exclusions.
import json,re,collections,datetime as dt,sys
sys.path.insert(0,'.')
from aliases import alias,NOISE2
from pm_families import F,PM_EXCLUDE
used=json.load(open('used3.json')); UK=set(used['keys']); UF=set(used['families'])
def pt(s):
    s=s.replace(' ','T')
    if s.endswith('+00'): s+=':00'
    return dt.datetime.fromisoformat(s.replace('Z','+00:00'))
lo=dt.datetime(2026,6,1,tzinfo=dt.timezone.utc); hi=dt.datetime(2026,12,1,23,59,tzinfo=dt.timezone.utc)
NOISE=re.compile(r'(\bvs\.?\b|Up or Down|Bitcoin|Ethereum|Solana|XRP|crypto|token|\bprice\b|tweets?|temperature|°|O/U|Spread|NFL|NBA|NHL|MLB|UFC|F1|Premier League|Champions League|World Cup|Open\b|Grand Slam|Super Bowl|Stanley Cup|Finals|playoffs|MVP|draft|play for|LoL|Worlds 2026|Counter-Strike|Dota|Valorant|say |mention|stock|S&P|Nasdaq|market cap|largest company|FDV|airdrop|launch a token|close above|close below|hit \$)',re.I)
PEX={str(i):r for r,ids in PM_EXCLUDE.items() for i in ids}
ev=json.load(open('pm_events_daysonly.json')); rows=[]; R=collections.Counter()
vol=lambda m: float(m.get('volumeNum') or m.get('volume') or 0)
for e in ev:
    ms=[m for m in e.get('markets',[]) if m.get('umaResolutionStatus')=='resolved' and m.get('closedTime') and m.get('clobTokenIds') and vol(m)>=10000]
    if not ms: R['no_resolved_market_with_10k_volume']+=1; continue
    if NOISE.search(e['title']) or NOISE2.search(e['title']): R['noise_series']+=1; continue
    if not all(lo<=pt(m['closedTime'])<=hi for m in ms): R['settled_outside_window']+=1; continue
    if any('polymarket:'+m['conditionId'] in UK for m in e.get('markets',[])): R['used_event_key_in_event']+=1; continue
    if PEX.get(str(e['id'])): R['batch2_manual_exclusion']+=1; continue
    f=F.get(str(e['id']))
    if f and f in UF: R['batch2_family_now_used']+=1; continue
    a=alias(e['title']+' '+' '.join(m.get('question','') for m in ms[:3]))
    if a: R['alias:'+a[:40]]+=1; continue
    rows.append(dict(event_id=e['id'],slug=e.get('slug'),title=e['title'],b2fam=f,floor20=any(vol(m)>=20000 for m in ms),n=len(ms),vol=round(sum(vol(m) for m in ms))))
json.dump(rows,open('p_pool3b.json','w'),indent=0); json.dump(R,open('p_reasons3b.json','w'),indent=0)
print(len(ev),len(rows),sum(r['floor20'] for r in rows),sum(bool(r['b2fam']) for r in rows)); print(R.most_common(25))
