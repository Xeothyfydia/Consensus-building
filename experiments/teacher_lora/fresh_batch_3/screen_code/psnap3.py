# Batch 3 Polymarket snapshots: batch 2 psnap logic with the batch 3 family map; Yes token chosen by outcome name;
# per family, pick at the 20k market-volume floor, else (recorded as volume_floor=10000) at the 10k floor.
import json,subprocess,time,datetime as dt,sys,collections,os,hashlib
sys.path.insert(0,'.')
from pm_families3 import F3 as F
UTC=dt.timezone.utc
def pt(s):
    s=s.replace(' ','T')
    if s.endswith('+00'): s+=':00'
    return dt.datetime.fromisoformat(s.replace('Z','+00:00'))
def day10(d): return dt.datetime(d.year,d.month,d.day,10,tzinfo=UTC)
def get(u):
    f='pcache/'+hashlib.md5(u.encode()).hexdigest()
    if os.path.exists(f): return json.load(open(f))
    for i in range(6):
        r=subprocess.run(['curl','-s','-m','60','-A','Mozilla/5.0','-w','\n%{http_code}',u],capture_output=True,text=True)
        body,_,code=r.stdout.rpartition('\n')
        if code=='200': d=json.loads(body); json.dump(d,open(f,'w')); return d
        time.sleep(3*(i+1))
    return None
def yes_tok(m):
    o=json.loads(m['outcomes']); return json.loads(m['clobTokenIds'])[o.index('Yes')] if 'Yes' in o else None
def price_at(tok,t):
    ts=int(t.timestamp())
    for w in range(2):
        e=ts-w*7*86400
        d=get(f"https://clob.polymarket.com/prices-history?market={tok}&startTs={e-7*86400}&endTs={e}&fidelity=60")
        h=[r for r in (d or {}).get('history',[]) if r['t']<=ts]
        if h: t0,p=max((r['t'],r['p']) for r in h); return p,dt.datetime.fromtimestamp(t0,UTC)
    return None,None
vol=lambda m: float(m.get('volumeNum') or m.get('volume') or 0)
ev={str(e['id']):e for f in ('pm_events_10k.json','pm_events_daysonly.json') for e in json.load(open(f))}
fams=collections.defaultdict(list)
for eid,f in F.items(): fams[f].append(ev[eid])
def pick(es,floor,log):
    cands=[]
    for e in es:
        ms=[m for m in e['markets'] if m.get('umaResolutionStatus')=='resolved' and m.get('closedTime') and m.get('clobTokenIds') and vol(m)>=floor and yes_tok(m)]
        if not ms: continue
        latest=max(pt(m['closedTime']) for m in ms)
        end=pt(e['endDate']) if e.get('endDate') else latest
        cut=day10(min(latest,end))-dt.timedelta(days=3); snap=cut-dt.timedelta(days=21)
        for m in ms:
            if pt(m.get('startDate') or m.get('createdAt'))>snap: log['market_not_open_at_snapshot']+=1; continue
            if pt(m['closedTime'])<=snap: log['settled_before_snapshot']+=1; continue
            p,ot=price_at(yes_tok(m),snap)
            if p is None: log['no_price_at_snapshot']+=1; continue
            cands.append((abs(p-.5),p,ot,m,e,cut,snap))
    if not cands: return None
    _,p,ot,m,e,cut,snap=min(cands,key=lambda c:c[0]); flag=[]
    closed=pt(m['closedTime'])
    if closed<cut:
        cut=day10(closed)-dt.timedelta(days=3); snap=cut-dt.timedelta(days=21)
        flag.append('chosen market closed before default cutoff; cutoff moved to 3 days before close')
        p,ot=price_at(yes_tok(m),snap)
        if p is None or pt(m.get('startDate') or m['createdAt'])>snap: log['family_lost_after_cutoff_move']+=1; return None
    if (snap-ot).total_seconds()>86400: flag.append(f'last price point {round((snap-ot).total_seconds()/3600)}h before planned snapshot')
    if floor<20000: flag.append('admitted under the lowered 10k volume floor')
    o=json.loads(m['outcomes'])
    return dict(event_key='polymarket:'+m['conditionId'],family=None,market_question=m['question'],market_yes_subtitle=m.get('groupItemTitle') or '',
        rules_text=m['description'],crowd_probability=round(p,4),crowd_observed_at_utc=ot.isoformat(),planned_snapshot_utc=snap.isoformat(),
        forecast_as_of_utc=cut.isoformat(),review_flag='; '.join(flag),volume_floor=floor,market_volume=round(vol(m)),
        _settled=closed.isoformat(),_outcome=1 if json.loads(m['outcomePrices'])[o.index('Yes')]=='1' else 0,_n=len(cands))
out=[];log20=collections.Counter();log10=collections.Counter()
for fam,es in sorted(fams.items()):
    r=pick(es,20000,log20) or pick(es,10000,log10)
    if not r: print('none',fam,flush=True); continue
    r['family']=fam; out.append(r); print(fam,r['volume_floor'],r['crowd_probability'],r['planned_snapshot_utc'][:10],flush=True)
json.dump(out,open('p_snap3.json','w'),indent=1); json.dump(dict(floor20=log20,floor10=log10),open('p_snap3_log.json','w'))
print(len(out),sum(r['volume_floor']==20000 for r in out),log20,log10)
