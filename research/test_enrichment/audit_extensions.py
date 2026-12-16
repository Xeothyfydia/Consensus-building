"""Offline structural checks. Do not consume outcomes."""
import json,math,gzip
from pathlib import Path
from datetime import datetime,timedelta
root=Path(__file__).resolve().parent
def read(path):
    return list(map(json.loads,path.read_text().splitlines()))
def stamp(v):
    x=datetime.fromisoformat(v)
    assert x.utcoffset() is not None
    return x
old=root.parents[1]/'training_data/multi_checkpoint_v1/test_extension'
prior=[row for path in [*old.glob('batch*_events.jsonl'),old/'remaining_screened_queue.jsonl'] for row in read(path)]
parents={r['parent_event'] for r in prior}
assert len(parents)==17
families={r['family'] for r in read(root/'inventory.jsonl')+prior if 'family' in r}
for f in sorted(root.glob('*/*events.jsonl')):
    event,=read(f)
    assert event['parent_event'] not in parents and event['family'] not in families
    parents.add(event['parent_event'])
    families.add(event['family'])
    rows=read(f.with_name(f.name.replace('events','checkpoints')))
    timeline=read(f.with_name(f.name.replace('events','timeline')))
    assert len(rows)>=3 and len({r['entry_id'] for r in timeline})==len(timeline)
    candles=json.load(gzip.open(f.parent/"candles"/(event["event_key"].split(":")[1]+".json.gz")))
    assert candles["canonical_json_sha256"]==event["price_history"]["canonical_json_sha256"]
    quotes={p["t"]:p for p in candles["points"]}
    last=None
    prev=set()
    for r in rows:
        assert r['event_key']==event['event_key'] and r['family']==event['family']
        assert r['checkpoint_id']==event['event_key']+'@'+r['as_of_utc'][:10].replace('-','')
        a,q=map(stamp,[r['as_of_utc'],r['crowd_observed_at_utc']])
        assert stamp(event['market_open_utc'])<=q<a<stamp(event['close_utc'])
        assert a-q<=timedelta(days=7) and (last is None or a-last>=timedelta(days=7))
        b,h=r['yes_bid'],r['yes_ask']
        point=quotes[q.timestamp()]
        assert (b,h,r["crowd_probability"])==(point["bid"],point["ask"],point["p"])
        assert 0<=b<=h<=1 and h-b<=.10000001 and math.isclose(r['crowd_probability'],(b+h)/2,abs_tol=1e-10)
        visible=set(r['visible_entry_ids'])
        assert visible>prev and len(visible)>=5
        assert visible<={t['entry_id'] for t in timeline}
        for t in timeline:
            if t['entry_id'] in visible:
                v=stamp(t['available_by_utc'])
                assert v<q and v+timedelta(days=1)<=a
                assert t['text'] in r['input']
            else:
                assert t['text'] not in r['input']
        last,prev=a,visible
    print(event['event_key'],len(rows),[len(r['visible_entry_ids']) for r in rows])
