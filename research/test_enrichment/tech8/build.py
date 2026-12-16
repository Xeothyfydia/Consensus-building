"""Replay the Rocket Lab market and dated flight totals from cached sources."""
import datetime as dt
import gzip,html,json,re,hashlib
from pathlib import Path

D=Path.cwd()
R=D.parents[2]
urls=dict(line.split() for line in Path('sources.txt').read_text().splitlines())
def rows(name,data):
    (D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))

def build():
 candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXRKLBCOUNT*.json'))]
 assert len(candidates)==7
 sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
 code=sel['event_key']; parent=sel['parent_event']; family='rocket-lab-launch-count-h2-2026'
 assert code=='kalshi:KXRKLBCOUNT-27JAN-7'
 sel['question']='Will Rocket Lab Corporation have more than 7 launches after June 29, 2026 at 4:00pm ET and before January 2027?'
 ts=dt.datetime.fromisoformat
 sitemap=gzip.open('sitemap.xml.gz').read().decode()
 modified=dict(re.findall(r'<loc>(.*?)</loc>\s*<lastmod>(.*?)</lastmod>',sitemap))
 evidence=[
 ('03-06','March 6th','83rd launch overall'),
 ('03-21','March 21, 2026','launch count to 84'),
 ('03-28','28 March 2026','85 th launch overall'),
 ('05-22','May 22, 2026','launch count to 88'),
 ('06-27','27 June, 2026','launch tally to 91 missions'),
 ('08-06','Aug 06, 2026','92nd overall Electron mission'),
 ('08-21','21 August, 2026','93rd overall Electron launch'),
 ('09-03','03 September, 2026','94th Electron rocket'),
 ('09-11','September 11, 2026','95th launch overall'),
 ('09-19','September 19, 2026','96th Electron flight'),
 ('09-26','26 September, 2026','97th Electron launch'),
 ('10-23','23 October, 2026','98th Electron launch')]
 events=[]
 for k,(date,anchor,fragment) in zip(urls,evidence,strict=True):
  raw=gzip.open(k+'.gz').read()
  text=' '.join(html.unescape(re.sub('<[^>]*>',' ',raw.decode())).split())
  assert anchor in text and fragment in text,k
  total=int(re.search(r'\d+',fragment)[0])
  day=dt.date.fromisoformat('2026-'+date)
  bound=max(day,ts(modified[urls[k]]).date())
  available=(bound+dt.timedelta(days=1)).isoformat()+'T08:00:00+00:00'
  fact=f'Rocket Lab reported a cumulative total of {total} Electron launches.'
  events.append(dict(entry_id=f'rklb26-{total}',source_url=urls[k],publication_date=day.isoformat(),available_by_utc=available,raw_source_sha256=hashlib.sha256(raw).hexdigest(),text=fact,series='Cumulative Electron launches',value=total,unit='launches',sitemap_lastmod=modified[urls[k]]))
 abbr='rklb'
 check=[]
 for n,p in enumerate(sel['checkpoints'],1):
  available=[x for x in events if ts(x['available_by_utc'])<ts(p['crowd_observed_at_utc']) and ts(x['available_by_utc'])+dt.timedelta(hours=24)<=ts(p['as_of_utc'])]
  ids=[x['entry_id'] for x in available];assert len(ids)>=5;assert not check or set(ids)>set(check[-1]['visible_entry_ids'])
  t=p['as_of_utc'][:10].replace('-',''); cid=code+'@'+t
  prompt='Question: '+sel['question']+'\n\nResolution criteria: '+sel['rules_primary']+'\n\nTimeline:\n'+'\n'.join(f"{x['publication_date']}: {x['text']}" for x in available)+f"\n\nAs of {p['as_of_utc']}. Crowd YES probability: {p['crowd_probability']}."
  check.append(dict(checkpoint_id=cid,event_key=code,parent_event=parent,split='test_extension',family=family,position=n,of=len(sel['checkpoints']),**p,visible_entry_ids=ids,input=prompt))
 assert len(check)>=3
 assert [p["visible_entry_ids"][-1] for p in check]==[f"rklb26-{v}" for v in (91,92,93,97,98)]
 for prev,p in zip(check,check[1:]):
  assert any(ts(prev["as_of_utc"])<ts(x["available_by_utc"]) and ts(x["available_by_utc"])+dt.timedelta(days=1)<ts(p["crowd_observed_at_utc"]) and ts(x["available_by_utc"])+dt.timedelta(days=2)<=ts(p["as_of_utc"]) for x in events)
 z={k:sel[k] for k in ('event_key','parent_event','question','rules_primary','market_open_utc','close_utc','decisive_bound_utc','window_start_utc','price_history')}
 z['family']=family;z['eligible_sibling_contracts']=[r['event_key'] for r in sorted(candidates,key=lambda x:x['event_key'])]
 z['selection_rule']='Screen one parent, then choose the qualifying contract whose middle checkpoint midpoint is closest to 0.5 (upper middle for an even count); break ties by venue market ID.'
 z['quote_method']='Daily native YES bid/ask closes; midpoint, maximum spread 0.10 and maximum candle age seven days. Timestamp is the interval end, not the time of an individual trade.'
 existing=set()
 for p in [R/'training_data/multi_checkpoint_v1/full/checkpoints.jsonl',R/'training_data/multi_checkpoint_v1/pilot/checkpoints.jsonl',*(R/f'training_data/simple_forecasting_v1/verification/{s}.jsonl' for s in ('train','test','validation'))]:
  for l in p.open():
   r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key']
   if re.search(r"rocket lab|rklb",question,re.I):
    assert r["family"]=="rocket-lab-neutron-first-launch" and "Neutron" in question and (p.parent.name=="full" and r["split"]=="test" or p.name=="test.jsonl")
  existing.add(str(p.relative_to(R)))
 z['disjointness_checked_against']=sorted(existing)
 rows(abbr+'_events.jsonl',[z]);rows(abbr+'_timeline.jsonl',events);rows(abbr+'_checkpoints.jsonl',check)
build()
