import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXUE-UK*.json'))]
assert len(candidates)==6
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='uk-unemployment-february-2026'
assert code.endswith('5.2')
sel['question']='Will the UK unemployment rate for February 2026 be above 5.2%?'
ts=dt.datetime.fromisoformat
events=[]
urls={**json.loads(Path('ukurls.json').read_text()),'b5march':json.loads(Path('burls.json').read_text())['5march']}
for month in ('january','february','march'):
 urls['d'+month]='https://www.bankofengland.co.uk/decision-maker-panel/2026/'+month+'-2026'
for k,date,text in [
('january','01-20','The UK Office for National Statistics (ONS) estimated unemployment at 5.1% among people aged 16 and over in September–November 2025.'),
('djanuary','02-05','Firms in the Bank of England Decision Maker Panel reported annual employment growth of -0.6% in the three months to January and expected -0.2% growth over the next year.'),
('february','02-17','ONS estimated unemployment at 5.2% in October–December 2025 and the employment rate for ages 16–64 at 75.0%.'),
('february','02-17','The provisional ONS estimate for January showed UK payroll employment down 11,000 on the month and 134,000 on the year.'),
('february','02-17','ONS provisionally put the January UK Claimant Count at 1.691 million, up on the month and down on the year.'),
('b5march','03-05','ONS reported that 20% of businesses with at least ten employees had difficulty recruiting in January, down nine percentage points from October.'),
('dfebruary','03-05','The Bank of England panel reported annual employment growth of -0.2% in the three months to February, compared with a revised -0.5% for the three months to January. Expected employment growth rose to 0.1%.'),
('march','03-19','ONS estimated unemployment at 5.2% for November–January. The employment rate for ages 16–64 reached 75.1%.'),
('march','03-19','ONS revised the January monthly change in payroll employment to a gain of 6,000 and provisionally estimated another 20,000 increase in February.'),
('march','03-19','The provisional ONS Claimant Count for February was 1.692 million, up on the month and down on the year.'),
('dmarch','04-02','Bank of England panel firms reported annual employment growth of -0.3% in the three months to March, down from -0.2% for the three months to February. Their expected growth over the next year held at 0.1%.')]:
 raw=gzip.open(k+'.htm.gz').read()
 day=dt.date.fromisoformat('2026-'+date)
 assert day.strftime('%-d %B %Y') in ' '.join(re.sub('<.*?>',' ',raw.decode()).split())
 events.append(dict(entry_id=f'uklab26-{len(events)+1:02}',source_url=urls[k],publication_date=day.isoformat(),available_by_utc=(day+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00',raw_source_sha256=hashlib.sha256(raw).hexdigest(),text=text))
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
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'(UK|United Kingdom).*unemployment.*Feb',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('batch5_events.jsonl',[z]);rows('batch5_timeline.jsonl',events);rows('batch5_checkpoints.jsonl',check)
