import json,urllib.request,time,datetime as dt,sys,os,hashlib,re,collections
sys.path.insert(0,'.')
from k_arch_families import A
UTC=dt.timezone.utc
H={'User-Agent':'ConsensusBuildingResearch/1.0','Accept':'application/json'}
os.makedirs('kcache',exist_ok=True)
def get(u):
    f='kcache/'+hashlib.md5(u.encode()).hexdigest()
    if os.path.exists(f): return json.load(open(f))
    for i in range(30):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=60)); json.dump(d,open(f,'w')); time.sleep(1.2); return d
        except urllib.error.HTTPError as e:
            if e.code in (429,500,502,503,504): time.sleep(min(60,3*(i+1))); continue
            raise
        except Exception: time.sleep(10)
    raise RuntimeError('gave up')
P=lambda s: dt.datetime.fromisoformat(s.replace('Z','+00:00'))
def day10(d): return dt.datetime(d.year,d.month,d.day,10,tzinfo=UTC)
MON={m:i+1 for i,m in enumerate('JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split())}
def ticker_date(t):
    m=re.search(r'-(\d{2})(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)(\d{2})(?:\b|$|-)',t)
    if not m: return None
    try: return dt.datetime(2000+int(m.group(1)),MON[m.group(2)],int(m.group(3)),tzinfo=UTC)
    except ValueError: return None
def two_sided(k):
    try:
        b=float(k['yes_bid'].get('close_dollars') or k['yes_bid']['close']); a=float(k['yes_ask'].get('close_dollars') or k['yes_ask']['close'])
    except Exception: return None
    if b<=0 or a>=1 or a<b: return None
    return (a+b)/2
def candles_batch(tickers,snap):
    s=int(snap.timestamp()); out={}
    for t in tickers:
        d=get(f"https://api.elections.kalshi.com/trade-api/v2/historical/markets/{t}/candlesticks?start_ts={s-7*86400}&end_ts={s}&period_interval=60")
        out[t]=d.get('candlesticks',[])
    return out
def last_quote(cs,snap):
    s=int(snap.timestamp())
    q=[(k['end_period_ts'],two_sided(k)) for k in cs if k['end_period_ts']<=s]
    q=[x for x in q if x[1] is not None]
    return max(q) if q else (None,None)
ELECTION=dt.datetime(2026,11,2,10,tzinfo=UTC)
NOV3={'california-voter-id-initiative-2026','iowa-income-tax-supermajority-amendment-2026','bexar-county-judge-election-2026','harris-county-judge-election-2026','williamson-county-judge-election-2026','san-francisco-district-8-supervisor-election-2026','chicago-board-of-education-president-election-2026','providence-democratic-mayoral-primary-2026'}
lo=dt.datetime(2026,6,1,tzinfo=UTC); hi=dt.datetime(2026,12,1,23,59,tzinfo=UTC)
used=set(json.load(open('used.json'))['keys'])
fams=collections.defaultdict(list)
for l in open('kalshi_arch_events.jsonl'):
    x=json.loads(l); ms=[m for m in x['markets'] if m.get('result') in ('yes','no') and m.get('settlement_ts')]
    if not ms or not all(lo<=P(m['settlement_ts'])<=hi for m in ms): continue
    if sum(float(m.get('volume_fp') or 0) for m in ms)<20000: continue
    if any('kalshi:'+m['ticker'] in used for m in ms): continue
    fams[A[x['series_ticker']]].append(x)
log=collections.Counter(); out=[]
for fam,es in sorted(fams.items()):
    cands=[]
    for x in es:
        ms=[m for m in x['markets'] if m.get('result') in ('yes','no') and m.get('settlement_ts')]
        latest=max(P(m['close_time']) for m in ms)
        cut=day10(latest)-dt.timedelta(days=3); flags=[]
        td=ticker_date(x['event_ticker'])
        if td and day10(td)-dt.timedelta(days=1)<cut: cut=day10(td)-dt.timedelta(days=1); flags.append('cutoff moved before the date in the event ticker')
        if (fam.endswith('ballot-measures-2026') or fam in NOV3) and cut>ELECTION:
            cut=ELECTION; flags.append('cutoff capped at 2 Nov 2026 (US general election on 3 Nov)')
        snap=cut-dt.timedelta(days=21)
        live=[]
        for m in ms:
            if P(m['open_time'])>snap: log['market_not_open_at_snapshot']+=1; continue
            if P(m['settlement_ts'])<=snap: log['settled_before_snapshot']+=1; continue
            live.append(m)
        if not live: continue
        cs=candles_batch([m['ticker'] for m in live],snap)
        for m in live:
            t,p=last_quote(cs.get(m['ticker'],[]),snap)
            if p is None: log['no_two_sided_quote_at_snapshot']+=1; continue
            cands.append((abs(p-.5),p,t,m,x,cut,snap,list(flags)))
    if not cands: log['family_no_snapshot']+=1; print('none',fam,flush=True); continue
    _,p,t,m,x,cut,snap,flags=min(cands,key=lambda c:c[0])
    st=P(m['settlement_ts'])
    if st<cut:
        cut=day10(st)-dt.timedelta(days=3); snap=cut-dt.timedelta(days=21)
        flags.append('chosen market settled before default cutoff; cutoff moved to 3 days before settlement')
        if P(m['open_time'])>snap: log['family_lost_after_cutoff_move']+=1; print('lost',fam); continue
        cs=candles_batch([m['ticker']],snap); t,p=last_quote(cs.get(m['ticker'],[]),snap)
        if p is None: log['family_lost_after_cutoff_move']+=1; print('lost',fam); continue
    ot=dt.datetime.fromtimestamp(t,UTC)
    if (snap-ot).total_seconds()>86400: flags.append(f'last two-sided quote {round((snap-ot).total_seconds()/3600)}h before planned snapshot')
    rules=(m.get('rules_primary') or '')+('\n\n'+m['rules_secondary'] if m.get('rules_secondary') else '')
    out.append(dict(event_key='kalshi:'+m['ticker'],family=fam,market_question=m.get('title') or x['title'],market_yes_subtitle=m.get('yes_sub_title') or '',
        rules_text=rules,crowd_probability=round(p,4),crowd_observed_at_utc=ot.isoformat(),planned_snapshot_utc=snap.isoformat(),
        forecast_as_of_utc=cut.isoformat(),review_flag='; '.join(flags),_settled=m['settlement_ts'],_outcome=1 if m['result']=='yes' else 0,_n=len(cands)))
    print(fam,round(p,3),snap.date(),flush=True)
json.dump(out,open('k_arch_snap.json','w'),indent=1); json.dump(log,open('k_arch_snap_log.json','w'))
print(len(out),log)
