import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXUE-BR*.json'))]
assert len(candidates)==7
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='brazil-unemployment-february-2026'
assert code.endswith('5.6')
sel['question']='Will Brazil’s unemployment rate be above 5.6% for February 2026?'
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
texts={k:extract(v) for k,v in raw.items() if k!="q"}
assert re.search(rb'pnadc_202504_trimestre_caderno.pdf.{1,120}2026-02-26 09:00',raw['q'])
for k,date,proof,text in [
    ('202511', '2025-12-30', 'estimadaem5,2%', 'Brazil’s IBGE estimated unemployment at 5.2% in the three months through November, down from 6.1% a year earlier.'),
    ('202512', '2026-01-30', 'estimadaem5,1%', 'In the three months through December, IBGE put unemployment at 5.1%, compared with 5.6% in July–September and 6.2% a year earlier.'),
    ('202512', '2026-01-30', 'aproximadamente103,0milhões', 'IBGE estimated October–December employment at 103 million, up 565,000 from the previous quarter.'),
    ('202512', '2026-01-30', 'estimadoem58,9%', 'The share of Brazil’s working-age population in employment rose from 58.7% in July–September to 58.9% in October–December.'),
    ('202512', '2026-01-30', 'estimadaem13,4%', 'IBGE’s broader labour underutilization rate, which includes people working insufficient hours and the potential labour force, fell from 13.9% to 13.4% between Q3 and Q4.'),
    ('q4', '2026-02-20', 'umataxade7,1%', 'IBGE’s detailed fourth-quarter report showed regional unemployment ranging from 3.1% in the South to 7.1% in the Northeast.'),
    ('q4', '2026-02-20', '18a24anosdeidade,(11,4%)', 'Among Brazilians aged 18–24 the fourth-quarter unemployment rate was 11.4%. In the Northeast it was 16.7% for that age group.'),
    ('202601', '2026-03-05', 'estimadaem5,4%', 'In the three months through January, IBGE estimated unemployment at 5.4%, level with August–October and down from 6.5% a year earlier.'),
    ('202601', '2026-03-05', '5,9milhõesdepessoasdesocupadas', 'Brazil had about 5.9 million unemployed people in November–January, down 17.1% year on year.'),
    ('202601', '2026-03-05', 'estimadoem58,7%', 'The share of the working-age population employed in November–January was 58.7%, up 0.5 percentage points year on year.'),
    ('ipdf', '2026-03-13', '9,1%e7%', 'Ipea’s Q4 2025 microdata analysis reported year-on-year growth in average real usual earnings of 9.1% for self-employed workers and 7% for employees without formal contracts.'),
    ('ipdf', '2026-03-13', 'crescimentode2,6%', 'In the same Q4 analysis, average real usual earnings rose 2.6% year on year for private employees with formal contracts and 3.8% for public employees. These figures describe earnings among workers, not the unemployment rate.'),
]:
 source=k
 plain=texts[k]
 assert proof in plain, k
 day=dt.date.fromisoformat(date)
 stamp='Divulgadoem13demarçode2026' if k=='ipdf' else 'Publicadoem'+day.strftime('%d/%m/%Y')
 assert stamp in plain,k
 bound=dt.date(2026,2,26) if k=='q4' else day
 events.append(dict(entry_id=f'brue26-{len(events)+1:02}',source_url=urls[k],release_url=urls[source],publication_date=day.isoformat(),available_by_utc=(bound+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00',raw_source_sha256=hashlib.sha256(raw[k]).hexdigest(),text=text))
assert 'crescimentodarendade3,8%' in texts['ipdf']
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
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'Brazil.*unemployment|unemployment.*Brazil',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('brazil_events.jsonl',[z]);rows('brazil_timeline.jsonl',events);rows('brazil_checkpoints.jsonl',check)
candles=json.load(gzip.open('candles/'+code.split(':')[1]+'.json.gz'))
assert all(candles[key]==value for key,value in sel['price_history'].items())
for c in check:
 cutoff=ts(c['as_of_utc']).timestamp()
 latest=[v for v in candles['points'] if cutoff-604800<=v['t']<=cutoff and v['spread']<=.10][-1]
 assert (latest['t'],latest['bid'],latest['ask'],latest['p'])==(ts(c['crowd_observed_at_utc']).timestamp(),c['yes_bid'],c['yes_ask'],c['crowd_probability'])
 assert latest['t']<cutoff
