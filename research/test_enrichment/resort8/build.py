from pathlib import Path
from datetime import datetime,timedelta
import gzip,re,json,hashlib

base=Path(__file__).resolve().parent
def save(kind,rows):
    (base/f'tahoe_{kind}.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows))
matches=[json.loads(x.read_text()) for x in sorted(base.glob('KX*.json'))]
assert len(matches)==5
def order(m):
    rows=m['checkpoints']
    return abs(rows[len(rows)//2]['crowd_probability']-.5),m['event_key']
m=min(matches,key=order)
assert m['event_key']=='kalshi:KXHEAVENLYOPEN-27-22NOV26'
e={k:v for k,v in m.items() if k not in ('subject','anchors','checkpoints')}
e.update(family='heavenly-mountain-season-opening-2026',
         eligible_sibling_contracts=[r['event_key'] for r in matches],
         selection_rule='Closest middle quote to 0.5 among qualified siblings, upper middle, ties by ticker.')
raw=gzip.open(base/'CLITVL.gz').read()
url='https://mesonet.agron.iastate.edu/cgi-bin/afos/retrieve.py?limit=9999&pil=CLITVL&fmt=text&sdate=2026-08-01&edate=2026-11-10'
entries=[]
for block in raw.decode().split('\x01'):
    if 'SOUTH LAKE TAHOE CA CLIMATE SUMMARY FOR' not in block or not re.search(r'TEMPERATURE \(F\)\s+YESTERDAY',block):continue
    d=datetime.strptime(re.search(r'SUMMARY FOR (\w+ +\d+ 2026)',block)[1],'%B %d %Y').date()
    if not '2026-08-15'<=d.isoformat()<='2026-11-03' or (d-d.fromisoformat('2026-08-15')).days%4:continue
    if 'AM PDT ' not in block[:140] and 'AM PST ' not in block[:140]:continue
    pub=datetime.strptime(re.search(r'AM P[SD]T \w+ (\w+ +\d+ 2026)',block)[1],'%b %d %Y').date()
    assert pub==d+timedelta(days=1)
    lo=int(re.search(r'MINIMUM +(-?\d+)\s',block)[1])
    hi=int(re.search(r'MAXIMUM +(-?\d+)\s',block)[1])
    entries.append(dict(entry_id=f'TVL-{d}',source_url=url,publication_date=str(pub),
        available_by_utc=f'{pub+timedelta(days=1)}T08:00:00+00:00',raw_source_sha256=hashlib.sha256(raw).hexdigest(),
        observation_date=str(d),value=lo,high=hi,unit='F',series='South Lake Tahoe daily minimum',
        text=f'NWS South Lake Tahoe station on {d}: low {lo}°F and high {hi}°F.'))
entries.sort(key=lambda t:t['observation_date'])
assert len(set(t['entry_id'] for t in entries))==len(entries)==21,len(entries)
checks=[]
checks=[]
for i,p in enumerate(m['checkpoints'],1):
    a=datetime.fromisoformat(p['as_of_utc'])
    q=datetime.fromisoformat(p['crowd_observed_at_utc'])
    visible=[t for t in entries if datetime.fromisoformat(t['available_by_utc'])<min(q,a-timedelta(days=1))]
    text='Question: '+e['question']+'\n\nResolution criteria: '+e['rules_primary']+'\n\nTimeline (nearby station temperatures are indirect evidence only. Resort conditions and opening plans may differ):\n'
    text+='\n'.join(t['text'] for t in visible)+f"\n\nAs of {a.isoformat()}. Crowd YES probability: {p['crowd_probability']}."
    checks.append(dict(checkpoint_id=m['event_key']+'@'+a.strftime('%Y%m%d'),event_key=m['event_key'],
        family=e['family'],parent_event=e['parent_event'],split='test_extension',position=i,of=len(m['checkpoints']),
        visible_entry_ids=[x['entry_id'] for x in visible],input=text,**p))
save('events',[e])
save('timeline',entries)
save('checkpoints',checks)
print([len(r['visible_entry_ids']) for r in checks])
