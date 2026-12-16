from pathlib import Path
import gzip,hashlib,re,json,datetime as dt,calendar
D=Path(__file__).resolve().parent
R=D.parents[2]
def rows(name,data):(D/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data))
from zoneinfo import ZoneInfo
candidates=[json.loads(p.read_text()) for p in D.glob('KXFEDEMPLOYEES*.json')]
sel,=candidates
code=sel['event_key'];parent=sel['parent_event'];family='us-federal-employment-reduction-2026'
assert '50000' in sel['rules_primary']
ts=dt.datetime.fromisoformat
events=[]
for key in 'jolts_0107 empsit_0109 jolts_0205 empsit_0211 empsit_0306 jolts_0313'.split():
    raw=gzip.open(D/(key+'.htm.gz')).read()
    page=raw.decode('latin1')
    report,d=key.split('_')
    day=dt.datetime.strptime('2026'+d,'%Y%m%d').date()
    clock='10:00' if report=='jolts' else '8:30'
    assert clock+' a.m. (ET) '+day.strftime('%A, %B %-d, %Y') in page
    assert 'Last Modified Date:</strong> '+day.strftime('%B %d, %Y') in page
    when=dt.datetime.combine(day,dt.time(*map(int,clock.split(':'))),ZoneInfo('America/New_York')).astimezone(dt.timezone.utc)
    def row(k):
        body=page.split('id="'+k+'"')[1].split('</tr>')[0]
        assert '>Federal<' in body
        return [int(x.replace(',','')) for x in re.findall('datavalue">([-0-9,]+)',body)]
    def add(text):
        events.append(dict(entry_id=f'fed26-{len(events)+1:02}',source_url=f'https://www.bls.gov/news.release/archives/{key}2026.htm',publication_date=day.isoformat(),available_by_utc=when.isoformat(),raw_source_sha256=hashlib.sha256(raw).hexdigest(),text=text))
    if report=='jolts':
        month=['November 2025','December 2025','January 2026'][day.month-1]
        for i,name in enumerate(['job openings','hires','total separations','quits','layoffs and discharges'],1):
            assert f'id="jolts_table{i}.h.2.6">'+month[:3] in page
            value=row(f'jolts_table{i}.r.2.2.1')[4]*1000
            add(f'BLS JOLTS Table {i}, {month}: estimated federal {name} of {value:,} (seasonally adjusted).')
    else:
        month=['December 2025','January 2026','February 2026'][day.month-1]
        assert 'id="ces_table1.h.2.9">'+month[:3] in page
        v=row('ces_table1.r.1.2.1')
        assert v[7]-v[6]==v[8]
        add(f'BLS Employment Situation B-1 estimated {month} federal payroll employment at {v[7]*1000:,} seasonally adjusted, a monthly change of {v[8]*1000:+,}. The same vintage gives December 2025 as {v[8-day.month]*1000:,}.')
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
  r=json.loads(l);inp=r['input'];question=inp.splitlines()[0] if isinstance(inp,str) else inp['question'];assert r['family']!=family and r['event_key']!=code and parent not in r['event_key'] and not re.search(r'(federal employees|government employees|federal workforce)',question,re.I)
 existing.add(str(p.relative_to(R)))
z['disjointness_checked_against']=sorted(existing)
rows('fed_events.jsonl',[z]);rows('fed_timeline.jsonl',events);rows('fed_checkpoints.jsonl',check)
