import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXMORT*.json'))]
assert len(candidates)==7
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='us-freddie-mac-pmms-annual-high-2026'
assert code.endswith('T6.9')
sel['question']='Will the US 30-year fixed mortgage rate exceed 6.9% in 2026?'
ts=dt.datetime.fromisoformat
events=[]
for page in ['p6','p5','p4','p3','p2']:
 raw=gzip.open(page+'.gz').read()
 for line in raw.decode().splitlines():
  match=re.search(r'Va., ((?:April|May|June|July|Aug\.) \d+, 2026).*?PMMS .*?30-year fixed-rate mortgage \(FRM\) averaged (\d\.\d\d)%.*?href="(.*?)"',line)
  if not match:continue
  day=dt.datetime.strptime(match[1].replace('Aug.','August'),'%B %d, %Y').date()
  if day.isoformat()<'2026-04-09':continue
  rate=match[2]
  table=gzip.open('archive.gz','rt').read().split(day.strftime('%B %d, %Y')+'</strong>')[1].split('</table>')[0]
  assert rate+'%'==re.search(r'Average Rates</th>\s*<td[^>]*>([^<]+)',table)[1]
  events.append(dict(entry_id='pmms-'+day.strftime('%Y%m%d'),source_url='https://freddiemac.gcs-web.com/?page='+page[1],publication_date=day.isoformat(),available_by_utc=(day+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00',raw_source_sha256=hashlib.sha256(raw).hexdigest(),release_url='https://freddiemac.gcs-web.com'+match[3],text=f'Freddie Mac reported an average US 30-year fixed mortgage rate of {rate}%.'))
events.sort(key=lambda x:x['publication_date'])
assert len(events)==21
check=[]
for n,p in enumerate(sel['checkpoints'],1):
 available=[x for x in events if ts(x['available_by_utc'])<ts(p['crowd_observed_at_utc']) and ts(x['available_by_utc'])+dt.timedelta(hours=24)<=ts(p['as_of_utc'])]
 ids=[x['entry_id'] for x in available];assert len(ids)>=5;assert not check or set(ids)>set(check[-1]['visible_entry_ids'])
 t=p['as_of_utc'][:10].replace('-',''); cid=code+'@'+t
 prompt='Question: '+sel['question']+'\n\nResolution criteria: '+sel['rules_primary']+'\n\nTimeline:\n'+'\n'.join(f"{x['publication_date']}: {x['text']}" for x in available)+f"\n\nAs of {p['as_of_utc']}. Crowd YES probability: {p['crowd_probability']:.3f}."
 check.append(dict(checkpoint_id=cid,event_key=code,parent_event=parent,split='test_extension',family=family,position=n,of=len(sel['checkpoints']),**p,visible_entry_ids=ids,input=prompt))
assert len(check)>=3
z={k:sel[k] for k in ('event_key','parent_event','question','rules_primary','market_open_utc','close_utc','decisive_bound_utc','window_start_utc','price_history')}
z['use']='shared-series sensitivity only'
z['family']=family;z['eligible_sibling_contracts']=[r['event_key'] for r in sorted(candidates,key=lambda x:x['event_key'])]
z['selection_rule']='Screen one parent, then choose the qualifying contract whose middle checkpoint midpoint is closest to 0.5 (upper middle for an even count); break ties by venue market ID.'
z['quote_method']='Daily native YES bid/ask closes; midpoint, maximum spread 0.10 and maximum candle age seven days. Timestamp is the interval end, not the time of an individual trade.'
existing=set()
for p in [R/'training_data/multi_checkpoint_v1/full/checkpoints.jsonl',R/'training_data/multi_checkpoint_v1/pilot/checkpoints.jsonl',*(R/f'training_data/simple_forecasting_v1/verification/{s}.jsonl' for s in ('train','test','validation'))]:
 for l in p.open():
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'(30.year|mortgage).*(in 2026|this year|during 2026)',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('batch4_events.jsonl',[z]);rows('batch4_timeline.jsonl',events);rows('batch4_checkpoints.jsonl',check)
