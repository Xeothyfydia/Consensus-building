import gzip
import re,datetime as dt,json,hashlib
from pathlib import Path
D=Path.cwd()
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXUE-JPN*.json'))]
assert len(candidates)==7
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key']; parent=sel['parent_event']; family='japan-unemployment-february-2026'
assert code.endswith('2.6')
sel['question']='Will Japan’s unemployment rate be above 2.6% for February 2026?'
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
    ('0122', '01-22', '11月は前月から横ばいの2.6', 'Japan’s Cabinet Office reported that November unemployment held at 2.6% as both employment and the size of the labour force rose.'),
    ('0122', '01-22', '12月調査で-38', 'The Cabinet Office reported a wider labour shortage in the Bank of Japan’s Tankan survey. The all-industry employment index fell from −36 in September to −38 in December.'),
    ('69302', '01-30', '有効求人倍率は1.19倍', 'Japan’s labour ministry reported 1.19 active job openings per applicant in December, up 0.01 from November after seasonal adjustment.'),
    ('69302', '01-30', '2.4%減', 'New job openings at public employment offices fell 2.4% year on year in December, according to the labour ministry’s unadjusted figures.'),
    ('s0209', '02-09', '48.647.2', 'The Cabinet Office’s January Economy Watchers survey showed a drop from 48.6 to 47.2 in the seasonally adjusted current conditions index among employment observers.'),
    ('s0209', '02-09', '50.848.3', 'Employment observers’ index for conditions two to three months ahead fell from 50.8 to 48.3 in the same January survey.'),
    ('0225', '02-25', '12月は前月から横ばいの2.6', 'The Cabinet Office reported December unemployment unchanged at 2.6%. Employment and the labour force shrank, while the number of unemployed people increased.'),
    ('0225', '02-25', '新規求人数は、減少傾向にあったが', 'The Cabinet Office saw signs that the decline in new job openings at public employment offices was ending.'),
    ('jil', '03-03', '完全失業率(季節調整値)は2.7%で前月に比べ0.1ポイントの上昇', 'Japan’s January seasonally adjusted unemployment rate rose 0.1 percentage point to 2.7%, according to the ministry release summarized by JILPT.'),
    ('70756', '03-03', '有効求人倍率は1.18倍', 'The labour ministry reported 1.18 active openings per applicant in January, down 0.02 from its revised December baseline. Active vacancies fell 0.1% and applicants increased 0.9% month on month.'),
    ('70756', '03-03', '4.6%減', 'Unadjusted new openings at public employment offices fell 4.6% year on year in January, including a 13.8% decline in accommodation and food services.'),
    ('s0309', '03-09', '47.247.6', 'In February the Economy Watchers current conditions index among employment observers rose to 47.6, up 0.4 points.'),
    ('s0309', '03-09', '48.346.4', 'The February Economy Watchers survey showed a further decline in employment observers’ outlook index to 46.4 from 48.3.'),
    ('boj', '03-19', 'improvementintheemploymentandincomesituation', 'The Bank of Japan reported improving employment and income conditions alongside resilient private consumption, despite higher prices.'),
    ('boj', '03-19', 'industrialproductionhavecontinuedtobemoreorlessflat', 'The Bank of Japan described exports and industrial production as broadly flat and business fixed investment as rising moderately.'),
]:
 source=k
 plain=texts[k]
 assert proof in plain, k
 day=dt.date.fromisoformat('2026-'+date)
 stamp='March19,2026' if k=='boj' else f'令和8年{day.month}月{day.day}日'
 if k=='jil': stamp='労働力調査(基本集計)―2026年(令和8年)1月分―3月3日総務省発表'
 assert stamp in plain
 events.append(dict(entry_id=f'jpue26-{len(events)+1:02}',source_url=urls[k],release_url=urls[source],publication_date=day.isoformat(),available_by_utc=(day+dt.timedelta(days=1)).isoformat()+'T00:00:00+00:00',raw_source_sha256=hashlib.sha256(raw[k]).hexdigest(),text=text))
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
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'Japan.*unemployment|unemployment.*Japan',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('japan_events.jsonl',[z]);rows('japan_timeline.jsonl',events);rows('japan_checkpoints.jsonl',check)
candles=json.load(gzip.open('candles/'+code.split(':')[1]+'.json.gz'))
assert all(candles[key]==value for key,value in sel['price_history'].items())
for c in check:
 cutoff=ts(c['as_of_utc']).timestamp()
 latest=[v for v in candles['points'] if cutoff-604800<=v['t']<=cutoff and v['spread']<=.10][-1]
 assert (latest['t'],latest['bid'],latest['ask'],latest['p'])==(ts(c['crowd_observed_at_utc']).timestamp(),c['yes_bid'],c['yes_ask'],c['crowd_probability'])
 assert latest['t']<cutoff
