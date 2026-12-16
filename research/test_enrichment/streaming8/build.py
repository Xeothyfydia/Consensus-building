from pathlib import Path
from datetime import datetime, timedelta
import json

base=Path(__file__).resolve().parent
def save(kind,rows):
    (base/f'album_{kind}.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows))

matches=[json.loads(x.read_text()) for x in sorted(base.glob('KX*.json'))]
assert len(matches)==7
def order(m):
    rows=m['checkpoints']
    return abs(rows[len(rows)//2]['crowd_probability']-.5),m['event_key']
m=min(matches,key=order)
assert m['event_key']=='kalshi:KXTOPALBUMSPOTIFYUSA-26-MOR'
e={k:v for k,v in m.items() if k not in ('subject','anchors','checkpoints')}
e.update(family='spotify-wrapped-us-albums-2026',
         question="Will Morgan Wallen’s I’m The Problem rank first on Spotify Wrapped’s 2026 US albums chart?",
         eligible_sibling_contracts=[r['event_key'] for r in matches],
         selection_rule='Closest middle quote to 0.5 among qualified siblings, upper middle, ties by ticker.')
entries=[]
for i,line in enumerate((base/'ranks.jsonl').read_text().splitlines()):
    r=json.loads(line)
    day=r['date']
    date=datetime.fromisoformat(day+'T00:00:00+00:00')
    assert date.date().isoformat()==(datetime(2026,5,2)+timedelta(weeks=i)).date().isoformat()
    assert 1<=r['rank']<=50 and day in r['url']
    entries.append(dict(entry_id=f'bb26-{day}',source_url=r['url'],publication_date=day,
        available_by_utc=(date+timedelta(days=2)).isoformat(),raw_source_sha256=r['sha256'],
        text=f"Billboard’s US Top Streaming Albums chart dated {day} ranked Morgan Wallen’s I’m The Problem at No. {r['rank']}."))
assert len(entries)==28
checks=[]
for i,p in enumerate(m['checkpoints'],1):
    a=datetime.fromisoformat(p['as_of_utc'])
    q=datetime.fromisoformat(p['crowd_observed_at_utc'])
    visible=[t for t in entries if datetime.fromisoformat(t['available_by_utc'])<min(q,a-timedelta(days=1))]
    text='Question: '+e['question']+'\n\nResolution criteria: '+e['rules_primary']+'\n\nTimeline (weekly multi-platform ranks, proxy only for annual Spotify streams):\n'
    text+='\n'.join(t['text'] for t in visible)+f"\n\nAs of {a.isoformat()}. Crowd YES probability: {p['crowd_probability']}."
    checks.append(dict(checkpoint_id=m['event_key']+'@'+a.strftime('%Y%m%d'),event_key=m['event_key'],
        family=e['family'],parent_event=e['parent_event'],split='test_extension',position=i,of=len(m['checkpoints']),
        visible_entry_ids=[x['entry_id'] for x in visible],input=text,**p))
save('events',[e])
save('timeline',entries)
save('checkpoints',checks)
print([len(r['visible_entry_ids']) for r in checks])
