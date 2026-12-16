import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXUE-RUS*.json'))]
assert len(candidates)==9
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='russia-unemployment-february-2026'
assert code.endswith('2.1')
sel['question']='Will Russia’s unemployment rate be above 2.1% for February 2026?'
import html
ts=dt.datetime.fromisoformat
events=[]
urls=json.loads(Path('sources.json').read_text())
raw={k:gzip.open(k+'.gz').read() for k in urls}
import subprocess,unicodedata
def extract(content):
 if content.startswith(b'%PDF'):
  txt=subprocess.check_output(['pdftotext','-layout','-','-'],input=content).decode()
 else:
  txt=html.unescape(re.sub('<[^>]+>', ' ',content.decode()))
 return ''.join(unicodedata.normalize('NFKC',txt).split())
texts={k:extract(v) for k,v in raw.items()}
for k,date,proof,text in [
    ('monitoring_0126.pdf', '02-03', '-23.2p', 'The Bank of Russia’s business survey put its staffing balance at −23.2 points in Q4 2025, up 1.9 points from Q3. Negative values indicate a shortage of staff.'),
    ('monitoring_0126.pdf', '02-03', '2.8p▼-1.3p', 'The survey balance for expected headcount changes was 2.8 points for Q1 2026, down 1.3 points from the previous quarter’s expectations.'),
    ('0226.pdf', '02-04', 'ноя.252,2', 'The Bank of Russia’s regional report put national unemployment at 2.2% in November 2025 after seasonal adjustment.'),
    ('0226.pdf', '02-04', 'окт.254,9', 'The same report showed annual real wage growth of 4.9% on a three-month moving average through October.'),
    ('1302', '02-13', 'reaching1.0%', 'The Bank of Russia reported GDP growth of 1.0% in 2025 and said stronger consumer demand helped activity accelerate in Q4.'),
    ('1302', '02-13', '50basispointsto15.50%', 'The Bank of Russia cut its key rate by 50 basis points to 15.5%. It reported that the share of surveyed firms experiencing labour shortages was at its lowest since mid-2023.'),
    ('monitoring_0226.pdf', '02-25', '0.2pinFebruary', 'The Bank of Russia’s business climate index fell from 1.5 points in January to 0.2 in February as firms reported weaker current demand.'),
    ('monitoring_0226.pdf', '02-25', '-7.8p▼-3.6p', 'The current conditions component fell 3.6 points to −7.8 in February, while the expectations component rose 1.2 points to 8.6.'),
    ('rsum', '02-26', '2,1%с.к.', 'In its February discussion summary the Bank of Russia put December unemployment at 2.1% after seasonal adjustment and reported a decline in vacancies.'),
    ('0326.pdf', '03-11', 'янв.262,1', 'The Bank of Russia’s March regional report showed seasonally adjusted national unemployment at 2.1% in January.'),
    ('0326.pdf', '03-11', 'дек.254,3', 'In the March report the three-month moving average of annual real wage growth was 4.3% through December.'),
    ('2003', '03-20', '50basispointsto15.00%', 'The Bank of Russia cut its key rate another 50 basis points to 15.0%. Its surveys indicated that a smaller share of firms faced labour shortages.'),
    ('28411', '03-20', 'recruitmentandwageindexationplans', 'The governor reported that firms had scaled back recruitment and wage indexation plans further. Fixed capital investment had edged down at the end of 2025 and totalled 42.5 trillion rubles for the year.'),
]:
 plain=texts[k]
 assert proof in plain, k
 day=dt.date.fromisoformat('2026-'+date)
 source=k
 if k.startswith('monitoring'):
  source='mm'
  pattern=urls[k].split('ru/')[-1]+'".{0,100}Published on '+day.strftime('%d %B %Y')
  assert re.search(pattern,raw['mm'].decode(),re.S)
 elif k.endswith('.pdf'):
  assert str(day.day)+('февраля' if day.month==2 else 'марта')+'2026года' in plain
 else:
  assert ('26февраля2026' if k=='rsum' else day.strftime('%d%B%Y')) in plain
  assert day.strftime('%d %b %Y') in raw[k].decode().split('zoom:last-modified')[1][:80]
 if k=='28411':assert '42.5trillion' in plain
 if k=='rsum':assert 'Снижаетсяколичествовакансий' in plain
 events.append(dict(entry_id=f'ruue26-{len(events)+1:02}',source_url=urls[k],release_url=urls[source],publication_date=day.isoformat(),available_by_utc=(day+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00',raw_source_sha256=hashlib.sha256(raw[k]).hexdigest(),text=text))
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
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'Russia.*unemployment|unemployment.*Russia',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('russia_events.jsonl',[z]);rows('russia_timeline.jsonl',events);rows('russia_checkpoints.jsonl',check)
candles=json.load(gzip.open('candles/'+code.split(':')[1]+'.json.gz'))
assert all(candles[key]==value for key,value in sel['price_history'].items())
for c in check:
 cutoff=ts(c['as_of_utc']).timestamp()
 latest=[v for v in candles['points'] if cutoff-604800<=v['t']<=cutoff and v['spread']<=.10][-1]
 assert (latest['t'],latest['bid'],latest['ask'],latest['p'])==(ts(c['crowd_observed_at_utc']).timestamp(),c['yes_bid'],c['yes_ask'],c['crowd_probability'])
 assert latest['t']<cutoff
