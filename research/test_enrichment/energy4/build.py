import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXESGDPQOQF*.json'))]
assert len(candidates)==3
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='spain-gdp-qoq-final-2026-q1'
assert code.endswith('0.6')
ts=dt.datetime.fromisoformat
events=[]
sel['rules_primary']=' '.join(sel['rules_primary'].split())
eurostat={'eu30042026':'2-30042026-bp','eu05062026ap':'2-05062026-ap'}
for k,day,values,text in [
 ('EPA1T26','04-28',['0.43%','170,300'],'Spain’s INE reported a 0.43% quarterly increase in seasonally adjusted employment in Q1. Unadjusted employment fell by 170,300.'),
 ('ICM0326','04-28',['1.2%','4.1%'],'INE reported that March retail sales at constant prices grew 1.2% monthly and 4.1% annually after seasonal and calendar adjustment.'),
 ('eu30042026','04-30',['Spain 0.7 0.6 0.8 0.6 2.9 2.7 2.6 2.7'],'Eurostat’s preliminary flash estimate showed Spanish real GDP growth of 0.6% quarter over quarter in Q1 after 0.8% in Q4. Eurostat flagged incomplete data and possible revisions.'),
 ('IPI0326','05-08',['2.3%','1.8%'],'INE reported that March industrial production rose 2.3% monthly and 1.8% annually after seasonal and calendar adjustment.'),
 ('SM0326','05-13',['35.0%','17.9%'],'INE reported that March company formations rose 35.0% from a year earlier and dissolutions increased 17.9%.'),
 ('ETDP0326','05-18',['2.2%'],'INE reported that registered home sales in March fell 2.2% year over year.'),
 ('IASS0326','05-21',['3.5%','7.7%'],'INE reported that March market services turnover grew 3.5% monthly and 7.7% annually after seasonal and calendar adjustment.'),
 ('ICN0326','05-21',['10.1%','8.1%'],'INE reported that March industrial turnover grew 10.1% monthly and 8.1% annually after seasonal and calendar adjustment.'),
 ('H0326','05-27',['46,661','9.0%'],'INE counted 46,661 home mortgages registered in March, up 9.0% from a year earlier.'),
 ('eu05062026ap','06-05',['Spain 0.7 0.6 0.8 0.6 2.9 2.7 2.6 2.7','Spain 0.7 0.7 0.8 0.3 3.0 2.7 2.6 2.6'],'Eurostat’s June 5 release still showed Spanish Q1 GDP growth of 0.6% quarter over quarter. Employment in persons rose 0.3% on the quarter in the national accounts.'),
 ('IPV1T26','06-08',['3.5%','12.9%'],'INE reported Q1 home prices up 3.5% quarter over quarter and 12.9% year over year.'),
 ('ETCL1T26','06-16',['1.4%','4.5%'],'INE reported that Q1 labour costs per worker rose 1.4% quarterly and 4.5% annually after seasonal and calendar adjustment.')]:
 raw=gzip.open(k+'.htm.gz').read()
 day=dt.date.fromisoformat('2026-'+day)
 page=' '.join(re.sub('<[^>]*>',' ',raw.decode()).split())
 assert day.strftime('%-d %B %Y') in page and all(v in page for v in values),k
 url='https://ec.europa.eu/eurostat/web/products-euro-indicators/w/'+eurostat[k] if k in eurostat else 'https://www.ine.es/dyngs/Prensa/en/'+k+'.htm'
 events.append(dict(entry_id=f'esgdp26-{len(events)+1:02}',source_url=url,publication_date=day.isoformat(),available_by_utc=(day+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00',raw_source_sha256=hashlib.sha256(raw).hexdigest(),text=text))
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
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'(Spain|Spanish).*GDP|GDP.*(Spain|Spanish)',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('spain_events.jsonl',[z]);rows('spain_timeline.jsonl',events);rows('spain_checkpoints.jsonl',check)
