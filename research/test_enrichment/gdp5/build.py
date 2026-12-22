import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXSAGDPQOQ*.json'))]
assert len(candidates)==6
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='south-africa-gdp-qoq-2026-q2'
assert code.endswith('0.4')
ts=dt.datetime.fromisoformat
events=[]
import subprocess
urls=dict(l.split() for l in Path('sources.txt').read_text().splitlines())
for k,date,terms,text in [
 ('ber','05-04',['52.6 in April from 49'],'The seasonally adjusted Absa manufacturing PMI rose to 52.6 in April from 49 in March.'),
 ('april','05-29',['R15.2','R190.6','R175.4'],'South Africa’s revenue service reported a preliminary April trade surplus of R15.2 billion, with exports of R190.6 billion and imports of R175.4 billion.'),
 ('ber','06-01',['50.8 in May'],'The Absa manufacturing PMI eased to 50.8 in May, still above the neutral level of 50.'),
 ('RMBBER-Business-Confidence-Index','06-02',['8 points to 39'],'The RMB/BER Business Confidence Index fell eight points to 39 in Q2, just below its long-term average of 40.'),
 ('Absa-Manufacturing-Survey','06-11',['1 index point to 31'],'The Absa Manufacturing Survey showed producer confidence up one point to 31 in Q2.'),
 ('BER-Retail-Survey','06-22',['five percentage points (% pts) to 31%'],'The Bureau for Economic Research reported that retail business confidence fell five percentage points to 31% in Q2.'),
 ('b2.pdf','06-23',['1.8% in April'],'The South African Reserve Bank reported a 1.8% April decline in its composite leading business cycle indicator. Eight of ten available components fell.'),
 ('may','06-30',['R1.8','R178.8','R180.6'],'The revenue service reported a preliminary May trade deficit of R1.8 billion, with exports of R178.8 billion and imports of R180.6 billion.'),
 ('ber','07-01',['50.8 to 47.3'],'The Absa manufacturing PMI dropped below neutral to 47.3 in June.'),
 ('power','07-17',['65.46%','21.73%','2026-07-17T17:30:33'],'Eskom reported an energy availability factor of 65.46% and an unplanned capability loss factor of 21.73% for April 1 through July 16, a period extending beyond Q2.'),
 ('b3.pdf','07-28',['0.3% in May','0.4% in April'],'The Reserve Bank reported a 0.3% May decline in its leading indicator. Its coincident indicator fell 0.4% in April as real trade sales and industrial production fell.'),
 ('june','07-31',['R17.8','R193.6','R175.8'],'The revenue service reported a preliminary June trade surplus of R17.8 billion, with exports of R193.6 billion and imports of R175.8 billion.'),
 ('b4.pdf','08-25',['1.4% in June','0.2% in May'],'The Reserve Bank reported a 1.4% June decline in its leading indicator, the third monthly fall in a row. Its coincident indicator declined 0.2% in May.')]:
 raw=gzip.open(k+'.gz').read()
 day=dt.date.fromisoformat('2026-'+date)
 page=subprocess.check_output(['pdftotext','-','-'],input=raw).decode() if k.endswith('.pdf') else raw.decode()
 page=' '.join(page.split())
 fmt='Date Uploaded: %B %d %Y' if 'ber.ac.za' in urls[k] else '%Y-%m-%d' if k=='power' else '%-d %B %Y'
 assert day.strftime(fmt) in page and all(v in page for v in terms),k
 events.append(dict(entry_id=f'zagdp26-{len(events)+1:02}',source_url=urls[k],publication_date=day.isoformat(),available_by_utc=(day+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00',raw_source_sha256=hashlib.sha256(raw).hexdigest(),text=text))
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
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'South Africa.*GDP|GDP.*South Africa',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('sa_events.jsonl',[z]);rows('sa_timeline.jsonl',events);rows('sa_checkpoints.jsonl',check)
