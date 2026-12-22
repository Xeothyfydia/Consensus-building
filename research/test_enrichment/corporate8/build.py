import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXSPACEXCOUNT-25*.json'))]
assert len(candidates)==6
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='spacex-annual-launch-count-2025'
assert code.endswith('-160')
sel['question']='Will SpaceX have more than 160 launches in 2025?'
import html
ts=dt.datetime.fromisoformat
events=[]
urls=json.loads(Path('sources.json').read_text())
raw={k:gzip.open(k+'.gz').read() for k in urls}
def clean(x):
 x=re.sub(r'<(script|style)\b[^>]*>.*?</\1>', ' ',x,flags=re.S)
 return ' '.join(html.unescape(re.sub(r'<[^>]+>', '',x)).split())
def timestamps(x):return sorted(set(re.findall(r'"date(?:Published|Modified)"\s*:\s*"([^"]+)"',x)))

for day,spec in sorted(urls.items()):
 body=raw[day].decode()
 n=spec['count']
 times=list(map(ts,timestamps(body)))
 assert times and all(t.utcoffset() is not None for t in times)
 assert min(times).date().isoformat()==max(times).date().isoformat()==day
 match=re.search(fr'\b{n}(?:st|nd|rd|th)? Falcon 9 (?:missions?|launch|flight) (?:of the year|of 2025|in 2025)',clean(body))
 assert match,day
 assert not events or n>events[-1]['value']
 bound=max(times).replace(hour=0,minute=0,second=0,microsecond=0)+dt.timedelta(days=1)
 text=f'Space.com reported {n} Falcon 9 launches so far in 2025.'
 events.append(dict(entry_id=f'falcon25-{n}',source_url=spec['url'],publication_date=day,
    last_dated_at_utc=max(times).isoformat(),available_by_utc=bound.isoformat(),series='Space.com reported Falcon 9 launches in 2025 to date',
    value=n,unit='launches',proof=match.group(),raw_source_sha256=hashlib.sha256(raw[day]).hexdigest(),text=text))
check=[]
for n,p in enumerate(sel['checkpoints'],1):
 available=[x for x in events if ts(x['available_by_utc'])<ts(p['crowd_observed_at_utc']) and ts(x['available_by_utc'])+dt.timedelta(hours=24)<=ts(p['as_of_utc'])]
 ids=[x['entry_id'] for x in available];assert len(ids)>=5;assert not check or set(ids)>set(check[-1]['visible_entry_ids'])
 t=p['as_of_utc'][:10].replace('-',''); cid=code+'@'+t
 prompt='Question: '+sel['question']+'\n\nResolution criteria: '+sel['rules_primary']+'\n\nTimeline:\n'+'\n'.join(f"{x['publication_date']}: {x['text']}" for x in available)+f"\n\nAs of {p['as_of_utc']}. Crowd YES probability: {p['crowd_probability']}."
 check.append(dict(checkpoint_id=cid,event_key=code,parent_event=parent,split='test_extension',family=family,position=n,of=len(sel['checkpoints']),**p,visible_entry_ids=ids,input=prompt))
assert len(check)==5
for prev,cur in zip(check,check[1:]):
 fresh=[x for x in events if x['entry_id'] in set(cur['visible_entry_ids'])-set(prev['visible_entry_ids'])]
 assert len(fresh)>=3
 for x in fresh:
  v=ts(x['available_by_utc'])
  assert ts(prev['as_of_utc'])<v and v+dt.timedelta(days=1)<ts(cur['crowd_observed_at_utc'])
  assert v+dt.timedelta(days=2)<=ts(cur['as_of_utc'])
z={k:sel[k] for k in ('event_key','parent_event','question','rules_primary','market_open_utc','close_utc','decisive_bound_utc','window_start_utc','price_history')}
z['research_status']='historical sensitivity only'
z['family']=family;z['eligible_sibling_contracts']=[r['event_key'] for r in sorted(candidates,key=lambda x:x['event_key'])]
z['selection_rule']='Screen one parent, then choose the qualifying contract whose middle checkpoint midpoint is closest to 0.5 (upper middle for an even count); break ties by venue market ID.'
z['quote_method']='Daily native YES bid/ask closes; midpoint, maximum spread 0.10 and maximum candle age seven days. Timestamp is the interval end, not the time of an individual trade.'
existing=set()
for p in [R/'training_data/multi_checkpoint_v1/full/checkpoints.jsonl',R/'training_data/multi_checkpoint_v1/pilot/checkpoints.jsonl',*(R/f'training_data/simple_forecasting_v1/verification/{s}.jsonl' for s in ('train','test','validation'))]:
 for l in p.open():
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'SpaceX.*launch.*(?:in |during )?2025|2025.*SpaceX.*launch',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('launch_events.jsonl',[z]);rows('launch_timeline.jsonl',events);rows('launch_checkpoints.jsonl',check)
candles=json.load(gzip.open('candles/'+code.split(':')[1]+'.json.gz'))
assert all(candles[key]==value for key,value in sel['price_history'].items())
for c in check:
 cutoff=ts(c['as_of_utc']).timestamp()
 latest=[v for v in candles['points'] if cutoff-604800<=v["t"]<cutoff and v['spread']<=.10][-1]
 assert (latest['t'],latest['bid'],latest['ask'],latest['p'])==(ts(c['crowd_observed_at_utc']).timestamp(),c['yes_bid'],c['yes_ask'],c['crowd_probability'])
 assert latest['t']<cutoff
