# Batch 3 Kalshi snapshots: batch 2 ksnap/ksnap_arch rules (cutoff 10:00 UTC 3 days before latest close, ticker-date cap, 2 Nov election cap,
# snapshot = cutoff - 21 days, hourly two-sided yes bid/ask midpoint at or before snapshot, one market per family closest to 0.5,
# early-settlement cutoff move). Event volume floor 20k per family, else 10k (recorded). Outcomes stored privately only.
import json,sys,datetime as dt,re,collections
sys.path.insert(0,'.')
from ksweep_get import get
from k_families3 import K3,kfam3
UTC=dt.timezone.utc; KB='https://api.elections.kalshi.com/trade-api/v2'
P=lambda s: dt.datetime.fromisoformat(s.replace('Z','+00:00'))
def day10(d): return dt.datetime(d.year,d.month,d.day,10,tzinfo=UTC)
MON={m:i+1 for i,m in enumerate('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split())}
def ticker_date(t):
    m=re.search(r'-(\d{2})(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)(\d{2})(?:\b|$|-)',t)
    if not m: return None
    try: return dt.datetime(2000+int(m.group(1)),MON[m.group(2)],int(m.group(3)),tzinfo=UTC)
    except ValueError: return None
def num(o,k):
    if not isinstance(o,dict): return None
    v=o.get(k+'_dollars') if o.get(k+'_dollars') is not None else o.get(k)
    try: return float(v)
    except (TypeError,ValueError): return None
def candles(t,snap,arch):
    s=int(snap.timestamp()); cs=[]
    if not arch:
        d=get(f'{KB}/markets/candlesticks?market_tickers={t}&start_ts={s-7*86400}&end_ts={s}&period_interval=60')
        for x in (d or {}).get('markets',[]): cs+=x.get('candlesticks',[])
    if arch or not cs:
        d=get(f'{KB}/historical/markets/{t}/candlesticks?start_ts={s-7*86400}&end_ts={s}&period_interval=60')
        cs+=(d or {}).get('candlesticks',[])
    return cs
def last_quote(t,snap,arch):
    s=int(snap.timestamp()); q=[]
    for k in candles(t,snap,arch):
        if k['end_period_ts']>s: continue
        b,a=num(k.get('yes_bid'),'close'),num(k.get('yes_ask'),'close')
        if b is not None and a is not None and b>0 and a<1 and a>=b: q.append((k['end_period_ts'],(a+b)/2))
    return max(q) if q else (None,None)
ELECTION=dt.datetime(2026,11,2,10,tzinfo=UTC); NOV3={'oklahoma-sq-832-minimum-wage-2026'}
pool=json.load(open('k3_pool.json')); arch=json.load(open('k3_arch_markets.json'))
nested={}
for fn in ('ksweep_events.jsonl','ksweep2_events.jsonl','ksweep3_events.jsonl','ksweep4_events.jsonl','ksweep5_events.jsonl'):
    for l in open(fn):
        x=json.loads(l)
        if x.get('markets'): nested[x['event_ticker']]=x
fams=collections.defaultdict(list)
for r in pool:
    f=kfam3(r['series'],r['event_ticker'])
    if f: fams[f].append(r)
def pick(rs,floor,log):
    cands=[]
    for r in rs:
        if r['vol']<floor: continue
        e=r['event_ticker']; isarch=r['archived']
        ms=arch[e] if isarch else nested[e]['markets']
        ms=[m for m in ms if m.get('result') in ('yes','no') and m.get('settlement_ts')]
        latest=max(P(m['close_time']) for m in ms); cut=day10(latest)-dt.timedelta(days=3); flags=[]
        td=ticker_date(e)
        if td and day10(td)-dt.timedelta(days=1)<cut: cut=day10(td)-dt.timedelta(days=1); flags.append('cutoff moved before the date in the event ticker')
        if kfam3(r['series'],r['event_ticker']) in NOV3 and cut>ELECTION: cut=ELECTION; flags.append('cutoff capped at 2 Nov 2026 (US general election on 3 Nov)')
        snap=cut-dt.timedelta(days=21)
        for m in ms:
            if P(m['open_time'])>snap: log['market_not_open_at_snapshot']+=1; continue
            if P(m['settlement_ts'])<=snap: log['settled_before_snapshot']+=1; continue
            t,p=last_quote(m['ticker'],snap,isarch)
            if p is None: log['no_two_sided_quote_at_snapshot']+=1; continue
            cands.append((abs(p-.5),p,t,m,r,cut,snap,list(flags),isarch))
    if not cands: return None
    _,p,t,m,r,cut,snap,flags,isarch=min(cands,key=lambda c:c[0])
    st=P(m['settlement_ts'])
    if st<cut:
        cut=day10(st)-dt.timedelta(days=3); snap=cut-dt.timedelta(days=21)
        flags.append('chosen market settled before default cutoff; cutoff moved to 3 days before settlement')
        if P(m['open_time'])>snap: log['family_lost_after_cutoff_move']+=1; return None
        t,p=last_quote(m['ticker'],snap,isarch)
        if p is None: log['family_lost_after_cutoff_move']+=1; return None
    ot=dt.datetime.fromtimestamp(t,UTC)
    if (snap-ot).total_seconds()>86400: flags.append(f'last two-sided quote {round((snap-ot).total_seconds()/3600)}h before planned snapshot')
    if floor<20000: flags.append('admitted under the lowered 10k volume floor')
    rules=(m.get('rules_primary') or '')+('\n\n'+m['rules_secondary'] if m.get('rules_secondary') else '')
    title=(nested.get(r['event_ticker']) or {}).get('title') or r['title']
    return dict(event_key='kalshi:'+m['ticker'],family=None,market_question=m.get('title') or title,market_yes_subtitle=m.get('yes_sub_title') or '',
        rules_text=rules,crowd_probability=round(p,4),crowd_observed_at_utc=ot.isoformat(),planned_snapshot_utc=snap.isoformat(),forecast_as_of_utc=cut.isoformat(),
        review_flag='; '.join(flags),volume_floor=floor,event_volume=r['vol'],source='kalshi_archive' if isarch else 'kalshi_live',
        _settled=m['settlement_ts'],_outcome=1 if m['result']=='yes' else 0,_n=len(cands))
out=[];l20=collections.Counter();l10=collections.Counter()
for fam,rs in sorted(fams.items()):
    x=pick(rs,20000,l20) or pick(rs,10000,l10)
    if not x: print('none',fam,flush=True); continue
    x['family']=fam; out.append(x); print(fam,x['volume_floor'],x['source'],x['crowd_probability'],x['planned_snapshot_utc'][:10],flush=True)
json.dump(out,open('k_snap3.json','w'),indent=1); json.dump(dict(floor20=l20,floor10=l10),open('k_snap3_log.json','w'))
print(len(out),sum(x['volume_floor']==20000 for x in out),sum(0.03<=x['crowd_probability']<=0.97 for x in out),l20,l10)
