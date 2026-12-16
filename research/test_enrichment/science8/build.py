import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXNAMEDSTORM*.json'))]
assert len(candidates)==8
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='eastern-pacific-named-storms-2026'
assert code.endswith('TOT-20')
ts=dt.datetime.fromisoformat
events=[]
# IEM responses contain reverse-chronological WMO bulletins separated by SOH.
urls=dict(line.split() for line in Path('sources.txt').read_text().splitlines())
reports=[]
for k,url in urls.items():
 raw=gzip.open(k+'.gz').read()
 sha=hashlib.sha256(raw).hexdigest()
 for msg in raw.decode('utf-8').split('\x01')[1:]:
  hit=re.search(r'^(Tropical Depression|Tropical Storm|Hurricane|Remnants [oO]f) (\S+) (?:Special )?Advisory Number +(\d+) *\nNWS National Hurricane Center Miami FL +(EP\d\d)2026\s*\n(\d+) (AM|PM) (PDT|MST|CST|HST|PST) (\w+ \w+ \d+ 2026)',msg,re.M)
  if not hit:continue
  kind,name,num,system,clock,ampm,tz,date=hit.groups()
  offset={'PDT':7,'MST':7,'CST':6,'HST':10,'PST':8}[tz]
  local=dt.datetime.strptime(date+' '+clock.zfill(4)+' '+ampm,'%a %b %d %Y %I%M %p')
  utc=local+dt.timedelta(hours=offset)
  wind=int(re.search(r'MAXIMUM SUSTAINED WINDS\.\.\.(\d+) MPH',msg)[1])
  reports.append((utc,system,int(num),kind,name,wind,url,sha,local.date()))
seen=set()
named=set()
for utc,system,num,kind,name,wind,url,sha,day in sorted(reports):
 if system in named:continue
 if kind=='Tropical Depression':
  if system in seen:continue
  detail=f'Tropical Depression {name}, {wind} mph.'
 elif kind in ('Tropical Storm','Hurricane'):
  named.add(system)
  detail=f'{kind} {name}, {wind} mph. Eastern Pacific named systems observed so far: {len(named)}.'
 else:
  if system not in seen:continue
  detail=f'Remnants of {name}, {wind} mph. No name observed for this system.'
 seen.add(system)
 fact=f'NHC {system} advisory {num} — {detail}'
 events.append(dict(entry_id=f'ep26-{system}-{num}',source_url=url,publication_date=day.isoformat(),available_by_utc=(utc.date()+dt.timedelta(days=1)).isoformat()+'T12:00:00+00:00',raw_source_sha256=sha,text=fact))
check=[]
for n,p in enumerate(sel['checkpoints'],1):
 available=[x for x in events if ts(x['available_by_utc'])<ts(p['crowd_observed_at_utc']) and ts(x['available_by_utc'])+dt.timedelta(hours=24)<=ts(p['as_of_utc'])]
 ids=[x['entry_id'] for x in available];assert len(ids)>=5;assert not check or set(ids)>set(check[-1]['visible_entry_ids'])
 t=p['as_of_utc'][:10].replace('-',''); cid=code+'@'+t
 prompt='Question: '+sel['question']+'\n\nResolution criteria: '+sel['rules_primary']+'\n\nTimeline:\n'+'\n'.join(f"{x['publication_date']}: {x['text']}" for x in available)+f"\n\nAs of {p['as_of_utc']}. Crowd YES probability: {p['crowd_probability']}."
 check.append(dict(checkpoint_id=cid,event_key=code,parent_event=parent,split='test_extension',family=family,position=n,of=len(sel['checkpoints']),**p,visible_entry_ids=ids,input=prompt))
# Check each transition adds genuinely new distinct named systems.
assert len(check)==5
assert [len(re.findall(r'named systems observed so far:',r['input'])) for r in check]==[3,6,12,17,20]
assert len(seen)==22 and len(named)==20
assert len({t['entry_id'] for t in events})==len(events)
for r in check:
 assert len(r['visible_entry_ids'])==len(set(r['visible_entry_ids']))
 assert r['input'].endswith(str(r['crowd_probability'])+'.')
z={k:sel[k] for k in ('event_key','parent_event','question','rules_primary','market_open_utc','close_utc','decisive_bound_utc','window_start_utc','price_history')}
z['family']=family;z['eligible_sibling_contracts']=[r['event_key'] for r in sorted(candidates,key=lambda x:x['event_key'])]
z['selection_rule']='Screen one parent, then choose the qualifying contract whose middle checkpoint midpoint is closest to 0.5 (upper middle for an even count); break ties by venue market ID.'
z['quote_method']='Daily native YES bid/ask closes; midpoint, maximum spread 0.10 and maximum candle age seven days. Timestamp is the interval end, not the time of an individual trade.'
existing=set()
for p in [R/'training_data/multi_checkpoint_v1/full/checkpoints.jsonl',R/'training_data/multi_checkpoint_v1/pilot/checkpoints.jsonl',*(R/f'training_data/simple_forecasting_v1/verification/{s}.jsonl' for s in ('train','test','validation'))]:
 for l in p.open():
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'(East|Pacific).*storm|storm.*Pacific',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('ep_events.jsonl',[z]);rows('ep_timeline.jsonl',events);rows('ep_checkpoints.jsonl',check)
