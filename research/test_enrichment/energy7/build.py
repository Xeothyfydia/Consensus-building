"""Independent per-parent quote selection and dated state-level AAA price reports."""
import datetime as dt
import gzip,html,json,re,hashlib
from pathlib import Path
from zoneinfo import ZoneInfo
D=Path.cwd()
R=D.parents[2]
urls=dict(line.split() for line in Path('sources.txt').read_text().splitlines())
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
def build(state,abbr,values):
 candidates=[json.loads(p.read_text()) for p in sorted(D.glob(f'KXAAAGASMAX{abbr.upper()}-26*.json'))]
 assert len(candidates)=={'fl':5,'ny':7}[abbr]
 sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
 code=sel['event_key']; parent=sel['parent_event']; family=f'us-{abbr}-aaa-regular-gasoline-maximum-2026'
 threshold=code.split('-')[-1]
 assert threshold=={'fl':'4.50','ny':'4.60'}[abbr]
 sel['question']=f'Will AAA’s average regular gasoline price for {state} exceed ${threshold} per gallon by December 31, 2026?'
 ts=dt.datetime.fromisoformat
 events=[]
 for k,amount in zip(sorted(k for k in urls if k.startswith(abbr)),values.split(),strict=True):
  raw=gzip.open(k+'.gz').read()
  page=raw.decode(errors='replace')
  text=' '.join(html.unescape(re.sub('<[^>]*>',' ',page)).split())
  if abbr=='fl':
   pub,mod=[ts(re.search('"'+field+'": "([^"]+)"',page)[1]) for field in ('datePublished','dateModified')]
   day=pub.astimezone(ZoneInfo('America/Chicago')).date()
   period=day-dt.timedelta(days=(day.weekday()+1)%7)
   assert mod>=pub and mod.strftime('%m%d')==k[2:]
   assert amount in text.split('TAMPA, FL,')[-1][:5000],k
   bound=max(mod.astimezone(dt.timezone.utc).date(),day)
  else:
   day=period=bound=dt.datetime.strptime("2026"+k[2:],'%Y%m%d').date()
   assert f'datetime="{day}T12:00:00Z"' in page
   assert re.search(r'New York State average[^$]{1,80}\$([0-9.]{4})',text)[1]==amount,k
  available=(bound+dt.timedelta(days=1)).isoformat()+'T08:00:00+00:00'
  fact=f'AAA reported an average gasoline price of ${amount} per gallon in {state} on {period.strftime("%B %-d")}.'
  events.append(dict(entry_id=f'aaa{abbr}26-{len(events)+1:02}',source_url=urls[k],publication_date=day.isoformat(),available_by_utc=available,raw_source_sha256=hashlib.sha256(raw).hexdigest(),text=fact))
 check=[]
 for n,p in enumerate(sel['checkpoints'],1):
  available=[x for x in events if ts(x['available_by_utc'])<ts(p['crowd_observed_at_utc']) and ts(x['available_by_utc'])+dt.timedelta(hours=24)<=ts(p['as_of_utc'])]
  ids=[x['entry_id'] for x in available];assert len(ids)>=5;assert not check or set(ids)>set(check[-1]['visible_entry_ids'])
  t=p['as_of_utc'][:10].replace('-',''); cid=code+'@'+t
  prompt='Question: '+sel['question']+'\n\nResolution criteria: '+sel['rules_primary']+'\n\nTimeline:\n'+'\n'.join(f"{x['publication_date']}: {x['text']}" for x in available)+f"\n\nAs of {p['as_of_utc']}. Crowd YES probability: {p['crowd_probability']}."
  check.append(dict(checkpoint_id=cid,event_key=code,parent_event=parent,split='test_extension',family=family,position=n,of=len(sel['checkpoints']),**p,visible_entry_ids=ids,input=prompt))
 assert len(check)>=3
 z={k:sel[k] for k in ('event_key','parent_event','question','rules_primary','market_open_utc','close_utc','decisive_bound_utc','window_start_utc','price_history')}
 z['family']=family;z['eligible_sibling_contracts']=[r['event_key'] for r in sorted(candidates,key=lambda x:x['event_key'])]
 z['selection_rule']='Screen one parent, then choose the qualifying contract whose middle checkpoint midpoint is closest to 0.5 (upper middle for an even count); break ties by venue market ID.'
 z['quote_method']='Daily native YES bid/ask closes; midpoint, maximum spread 0.10 and maximum candle age seven days. Timestamp is the interval end, not the time of an individual trade.'
 existing=set()
 for p in [R/'training_data/multi_checkpoint_v1/full/checkpoints.jsonl',R/'training_data/multi_checkpoint_v1/pilot/checkpoints.jsonl',*(R/f'training_data/simple_forecasting_v1/verification/{s}.jsonl' for s in ('train','test','validation'))]:
  for l in p.open():
   r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not (state.lower() in question.lower() and re.search(r"gas price|gasoline",question,re.I))
  existing.add(str(p.relative_to(R)))
 z['disjointness_checked_against']=sorted(existing)
 rows(abbr+'_events.jsonl',[z]);rows(abbr+'_timeline.jsonl',events);rows(abbr+'_checkpoints.jsonl',check)
build('Florida','fl','2.91 2.88 2.89 3.45 3.72 3.95 3.96 4.21 4.03 4.02 3.95')
build('New York','ny','2.99 2.99 2.99 3.00 3.01 3.40 3.62 3.86 3.93 4.07 4.13 4.11 4.19 4.46')
