from pathlib import Path
import gzip,hashlib,re,json,datetime as dt,calendar
D=Path(__file__).resolve().parent
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
import html
ts=dt.datetime.fromisoformat
candidates=[json.loads(p.read_text()) for p in sorted(D.glob('KXADP*.json'))]
assert len(candidates)==7
sel=min(candidates,key=lambda r:(abs(r['checkpoints'][len(r['checkpoints'])//2]['crowd_probability']-.5),r['event_key']))
code=sel['event_key'];parent=sel['parent_event'];family='us-adp-july-2026'
assert code.endswith('T50000')
events=[]
for i,url in enumerate((D/'urls').read_text().splitlines(),1):
    raw=gzip.open(D/f'adp{i:02}.htm.gz').read()
    s=' '.join(html.unescape(re.sub('<[^>]+>',' ',raw.decode())).split()).replace(' ,000',',000')
    day=dt.date.fromisoformat(url.split('/')[-1][:10])
    assert day.strftime('%b %-d, %Y') in s
    month=calendar.month_name[i-1 or 12]
    total=int(re.search('Increased-by-([0-9,]+)-Jobs-in-'+month,url)[1].replace(',',''))
    assert f'{total:,} jobs in {month}'.lower() in s.lower()
    goods,services=[int(re.search(k+': ([-0-9,]+)',s)[1].replace(',','')) for k in ('Goods-producing','Service-providing')]
    assert goods+services==total
    change=re.search(r'(\w+) total number of jobs added was (revised from [-0-9,]+ to [-0-9,]+|unchanged from [-0-9,]+)',s)
    for text in [f'ADP estimated a gain of {total:,} private jobs in {month}.',f'ADP {month} breakdown: goods-producing {goods:+,} jobs and service-providing {services:+,} jobs.',f'ADP said the {change[1]} change was {change[2]}.']:
        events.append(dict(entry_id=f'adp26-{len(events)+1:02}',source_url=url,publication_date=day.isoformat(),available_by_utc=(day+dt.timedelta(days=1)).isoformat()+'T12:00:00+00:00',raw_source_sha256=hashlib.sha256(raw).hexdigest(),text=text))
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
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'(ADP.*Jul)',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('adp_events.jsonl',[z]);rows('adp_timeline.jsonl',events);rows('adp_checkpoints.jsonl',check)
