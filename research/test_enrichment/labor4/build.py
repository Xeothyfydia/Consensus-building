import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXUE-FRA*.json'))]
assert len(candidates)==5
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='france-unemployment-q1-2026'
assert code.endswith('7.9')
sel['question']='Will the French unemployment rate be above 7.9% for Q1 2026?'
import html
ts=dt.datetime.fromisoformat
events=[]
urls=json.loads(Path('sources.json').read_text())
raw={k:gzip.open(k+'.gz').read() for k in urls}
for k,date,proof,text in [
    ('bdf1', '01-13', 'se stabilisent à 16 % en décembre', 'The Banque de France reported that 16% of surveyed firms had difficulty recruiting in December, unchanged from the previous month.'),
    ('dec', '01-30', 'France 7.3 7.7 7.7 7.7 7.7', 'Eurostat put seasonally adjusted French unemployment at 7.7% in December 2025, compared with 7.3% a year earlier.'),
    ('dec', '01-30', 'France 18.7 19.0 18.9 18.5 18.1', 'Eurostat estimated that French unemployment among under-25s fell from 18.5% in November to 18.1% in December.'),
    ('bdf2', '02-11', '17 % des entreprises en janvier', 'The Banque de France found that recruitment difficulties rose slightly in all three sectors surveyed in January, affecting 17% of firms overall.'),
    ('bdf2', '02-11', '23 % des chefs', 'In construction, 23% of respondents to the Banque de France survey reported recruitment difficulties in January.'),
    ('0403', '03-04', 'France 7.3 7.9 7.9 7.8 7.7', 'Eurostat estimated French unemployment at 7.7% in January. It revised the December estimate to 7.8%.'),
    ('0403', '03-04', 'France 18.5 21.4 21.4 21.2 20.9', 'Eurostat put French youth unemployment at 20.9% in January and revised the December figure to 21.2%.'),
    ('2-0603', '03-06', 'France 0.0 0.1 0.1 0.0 0.3 0.1 0.0 0.0', 'Eurostat reported that employment in France measured in persons was flat in Q4 2025, both quarter on quarter and year on year.'),
    ('2-0603', '03-06', 'France -0.1 -0.1 0.1 -0.1 -0.4 -0.7 -0.7 -0.7', 'Eurostat reported that hours worked in France fell 0.1% in Q4 from Q3 and 0.7% from a year earlier.'),
    ('bdf3', '03-10', '16 % des entreprises contre 17 %', 'The Banque de France reported that the share of firms facing recruitment difficulties fell from 17% in January to 16% in February.'),
    ('0104', '04-01', 'France 7.5 7.9 7.8 7.8 7.8', 'Eurostat put French unemployment at 7.8% in February, the same as its revised January estimate and up from 7.5% a year earlier.'),
    ('0104', '04-01', 'France 20.1 21.4 21.3 21.2 20.9', 'Eurostat put French youth unemployment at 20.9% in February, down from a revised 21.2% in January.'),
    ('bdf4', '04-13', '16 % des entreprises tous secteurs confondus', 'In March, 16% of firms still reported recruitment difficulties to the Banque de France. Difficulties increased slightly for skilled technical roles in industry and in construction.'),
    ('1504', '04-15', 'France 0.6 0.2 -0.1 -0.5 0.2 -0.8', 'Eurostat reported that French industrial production fell 0.8% in February after a 0.2% increase in January.'),
    ('2004', '04-20', 'France -2.6 -0.2 -0.8 2.0 -1.3 -1.4', 'Eurostat reported declines in French construction output of 1.3% in January and 1.4% in February, each relative to the previous month.'),
]:
 source=k
 plain=' '.join(html.unescape(re.sub('<[^>]+>', ' ',raw[k].decode())).split())
 assert proof in plain, k
 day=dt.date.fromisoformat('2026-'+date)
 if k.startswith('bdf'):
  month=['Janvier','Février','Mars','Avril'][day.month-1]
  assert f'Mise en ligne le {day.day} {month} 2026' in plain
 else:
  month=['January','February','March','April'][day.month-1]
  assert f'{day.day} {month} 2026' in plain
 events.append(dict(entry_id=f'frue26-{len(events)+1:02}',source_url=urls[k],release_url=urls[source],publication_date=day.isoformat(),available_by_utc=(day+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00',raw_source_sha256=hashlib.sha256(raw[k]).hexdigest(),text=text))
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
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'(France|French).*unemployment|unemployment.*(France|French)',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('france_events.jsonl',[z]);rows('france_timeline.jsonl',events);rows('france_checkpoints.jsonl',check)
candles=json.load(gzip.open('candles/'+code.split(':')[1]+'.json.gz'))
assert all(candles[key]==value for key,value in sel['price_history'].items())
for c in check:
 cutoff=ts(c['as_of_utc']).timestamp()
 latest=[v for v in candles['points'] if cutoff-604800<=v['t']<=cutoff and v['spread']<=.10][-1]
 assert (latest['t'],latest['bid'],latest['ask'],latest['p'])==(ts(c['crowd_observed_at_utc']).timestamp(),c['yes_bid'],c['yes_ask'],c['crowd_probability'])
 assert latest['t']<cutoff
