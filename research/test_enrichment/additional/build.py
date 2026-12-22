import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXUE-CAN*.json'))]
assert len(candidates)==1
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='canada-lfs-unemployment-below-6p5-before-2027'
assert code.endswith('6.5')
sel['question']='Will Canada’s monthly Labour Force Survey report unemployment below 6.5% after May 5, 2026 and before January 1, 2027?'
ts=dt.datetime.fromisoformat
events=[]
urls=json.loads(Path('sources.json').read_text())
raw={k:gzip.open(k+'.gz').read() for k in urls}
def data(k):
 return [[float(row[k+'_S'+str(n)]['v']) for n in [1,2]] for row in json.loads(raw[k])['observations'][-2:]]
bos,csce,mpr='BOS_2026Q1_C7','CSCE_2026Q1_C6','MPR_2026M04_EMPLOYMENT'
assert data(bos)==[[37,43],[48,43]]
assert data(mpr)==[[-32.9,4.4],[-31.5,6.8]]
assert [float(r[csce+'_S4']['v']) for r in json.loads(raw[csce])['observations'][-2:]]==[-.34,-.39]
for k,source,date,text in [
(bos,'bis','04-20','In the Bank of Canada’s first-quarter Business Outlook Survey, 48% of firms expected to increase employment over the next year, up from 37% the previous quarter.'),
(csce,'consumers','04-20','The Bank of Canada’s consumer survey labour market index moved from -0.34 in Q4 to -0.39 in Q1. Negative readings indicate views below the survey average.'),
(mpr,'conditions','04-29','In the Bank of Canada’s April Monetary Policy Report, the three-month moving average of monthly Labour Force Survey employment changes was -31,500 jobs in March, after -32,900 in February.'),
('conditions','conditions','04-29','The Bank of Canada estimated a first-quarter output gap between -1.5% and -0.5% and reported declining labour force participation.'),
('summary','summary','05-13','The Bank of Canada’s account of its April deliberations described a low job-finding rate and unemployment ranging from 6.5% to 7% for several months.'),
('labour','labour','05-26','The Bank of Canada reported April unemployment at 6.9% and a decline of 0.6 percentage points in the employment rate since January 2025.'),
('labour','labour','05-26','For Canadians aged 15–24, the Bank of Canada reported unemployment above 14%, compared with 9% in 2022.'),
('june24','june24','06-24','The Bank of Canada reported that a jump in May employment brought unemployment down to 6.6%. Employment had changed little overall since the start of the year.')]:
 day=dt.date.fromisoformat('2026-'+date)
 if k!=source: assert k.encode() in raw[source]
 events.append(dict(entry_id=f'calfs26-{len(events)+1:02}',source_url=urls[k],release_url=urls[source],publication_date=day.isoformat(),available_by_utc=(day+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00',raw_source_sha256=hashlib.sha256(raw[k]).hexdigest(),text=text))
check=[]
for n,p in enumerate(sel['checkpoints'],1):
 available=[x for x in events if ts(x['available_by_utc'])<ts(p['crowd_observed_at_utc']) and ts(x['available_by_utc'])+dt.timedelta(hours=24)<=ts(p['as_of_utc'])]
 ids=[x['entry_id'] for x in available];assert len(ids)>=5;assert not check or set(ids)>set(check[-1]['visible_entry_ids'])
 t=p['as_of_utc'][:10].replace('-',''); cid=code+'@'+t
 prompt='Question: '+sel['question']+'\n\nResolution criteria: '+sel['rules_primary']+'\n\nTimeline:\n'+'\n'.join(f"{x['publication_date']}: {x['text']}" for x in available)+f"\n\nAs of {p['as_of_utc']}. Crowd YES probability: {p['crowd_probability']:.3f}."
 check.append(dict(checkpoint_id=cid,event_key=code,parent_event=parent,split='test_extension',family=family,position=n,of=len(sel['checkpoints']),**p,visible_entry_ids=ids,input=prompt))
assert len(check)>=3
z={k:sel[k] for k in ('event_key','parent_event','question','rules_primary','market_open_utc','close_utc','decisive_bound_utc','window_start_utc','price_history')}
z['family']=family;z['eligible_sibling_contracts']=[r['event_key'] for r in sorted(candidates,key=lambda x:x['event_key'])]
z['selection_rule']='Screen one parent, then choose the qualifying contract whose middle checkpoint midpoint is closest to 0.5 (upper middle for an even count); break ties by venue market ID.'
z['quote_method']='Daily native YES bid/ask closes; midpoint, maximum spread 0.10 and maximum candle age seven days. Timestamp is the interval end, not the time of an individual trade.'
existing=set()
for p in [R/'training_data/multi_checkpoint_v1/full/checkpoints.jsonl',R/'training_data/multi_checkpoint_v1/pilot/checkpoints.jsonl',*(R/f'training_data/simple_forecasting_v1/verification/{s}.jsonl' for s in ('train','test','validation'))]:
 for l in p.open():
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'(Canada|Canadian).*unemployment|unemployment.*Canada',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('batch6_events.jsonl',[z]);rows('batch6_timeline.jsonl',events);rows('batch6_checkpoints.jsonl',check)
candles=json.load(gzip.open('candles/'+code.split(':')[1]+'.json.gz'))
assert all(candles[key]==value for key,value in sel['price_history'].items())
for c in check:
 cutoff=ts(c['as_of_utc']).timestamp()
 latest=[v for v in candles['points'] if cutoff-604800<=v['t']<=cutoff and v['spread']<=.10][-1]
 assert (latest['t'],latest['bid'],latest['ask'],latest['p'])==(ts(c['crowd_observed_at_utc']).timestamp(),c['yes_bid'],c['yes_ask'],c['crowd_probability'])
 assert latest['t']<cutoff
