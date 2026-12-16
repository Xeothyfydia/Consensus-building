import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXUE-MEX*.json'))]
assert len(candidates)==9
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='mexico-unemployment-february-2026'
assert code.endswith('2.4')
sel['question']='Will Mexico’s unemployment rate be above 2.4% for February 2026?'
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
    ('enec01', '01-23', 'decreció0.4%ennoviembre', 'Mexico’s statistics agency INEGI reported that employment at construction firms fell 0.4% month on month in November and 4.1% year on year.'),
    ('IOE2026_01', '01-26', 'sesituóen2.4porciento', 'INEGI’s national employment survey put December 2025 unemployment at 2.4%, unchanged from a year earlier.'),
    ('IOE2026_01', '01-26', 'en59.1porciento', 'In December, Mexico’s labour force numbered 61.9 million. Participation was 59.1%, down from 59.3% a year earlier.'),
    ('IOE2026_01', '01-26', 'en6.2porciento', 'INEGI reported that 6.2% of employed people were underemployed in December, down from 6.9% a year earlier.'),
    ('imai02', '02-11', 'actividadindustrialcreció0.2%', 'INEGI reported that seasonally adjusted industrial activity increased 0.2% in December from November and 1.5% year on year.'),
    ('emim02', '02-16', 'noregistróvariaciónatasamensual', 'Mexico’s manufacturing survey showed flat employment in December and a 0.1% decline in hours worked from November.'),
    ('immex02', '02-23', 'IMMEXtuvounalzade0.1%', 'At establishments in Mexico’s IMMEX export programme, seasonally adjusted employment increased 0.1% in December from November.'),
    ('enoe02', '02-24', 'unaTDde2.5%', 'INEGI estimated 1.6 million unemployed people in Q4 2025, or 2.5% of the labour force. Employment was up 298,000 from a year earlier.'),
    ('IOE2026_02', '02-26', 'sesituóen2.7%', 'Mexico’s January unemployment rate was 2.7%, unchanged from January 2025, according to INEGI.'),
    ('IOE2026_02', '02-26', 'en58.5porciento', 'In January the labour force numbered 61.3 million. Participation fell to 58.5% from 59.4% a year earlier.'),
    ('ee2026_03', '03-02', 'Personalocupadototal49.50.0', 'In INEGI’s February business survey, the manufacturing employment indicator held at 49.5 points. The construction employment indicator rose 0.8 points to 50.5.'),
    ('ee2026_03', '03-02', 'Personalocupadototal49.1-0.5', 'The same survey’s employment indicator rose 0.4 points to 53.2 in commerce and fell 0.5 points to 49.1 in private nonfinancial services.'),
    ('iplcumo2026_03', '03-06', 'IGPLEconbaseenhorastrabajadas0.5', 'INEGI’s economy-wide labour productivity index based on hours worked rose 0.5% in Q4 from Q3 and 0.9% year on year.'),
    ('imai03', '03-13', 'actividadindustrialdescendió1.1%', 'In January seasonally adjusted industrial activity fell 1.1% from December and 0.1% year on year, according to INEGI.'),
    ('emim03', '03-17', 'aumentó0.2%atasamensual', 'The January manufacturing survey showed a 0.2% monthly increase in employment, while hours worked fell 0.4%.'),
]:
 source=k
 plain=texts[k]
 assert proof in plain, k
 day=dt.date.fromisoformat('2026-'+date)
 month=['enero','febrero','marzo'][day.month-1]
 assert f'{day.day}de{month}de2026' in plain[:250],k
 events.append(dict(entry_id=f'mxue26-{len(events)+1:02}',source_url=urls[k],release_url=urls[source],publication_date=day.isoformat(),available_by_utc=(day+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00',raw_source_sha256=hashlib.sha256(raw[k]).hexdigest(),text=text))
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
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'Mexic.*unemployment|unemployment.*Mexic',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('mexico_events.jsonl',[z]);rows('mexico_timeline.jsonl',events);rows('mexico_checkpoints.jsonl',check)
candles=json.load(gzip.open('candles/'+code.split(':')[1]+'.json.gz'))
assert all(candles[key]==value for key,value in sel['price_history'].items())
for c in check:
 cutoff=ts(c['as_of_utc']).timestamp()
 latest=[v for v in candles['points'] if cutoff-604800<=v['t']<=cutoff and v['spread']<=.10][-1]
 assert (latest['t'],latest['bid'],latest['ask'],latest['p'])==(ts(c['crowd_observed_at_utc']).timestamp(),c['yes_bid'],c['yes_ask'],c['crowd_probability'])
 assert latest['t']<cutoff
