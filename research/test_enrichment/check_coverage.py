"""Reconcile checkpoint joins without reading labels, prices or answers."""
import json
from collections import Counter
from pathlib import Path
from datetime import datetime as ts, timedelta

here=Path(__file__).resolve().parent
def records(path):
    return list(map(json.loads,(here/path).read_text().splitlines()))

inv=records('inventory.jsonl')
rows=records('supplements.jsonl')
sources=sorted(here.glob('*/facts.jsonl'))
facts=[x for source in sources for x in records(source)]
assert len(inv)==len(rows)==443
by_id={r['checkpoint_id']:r for r in rows}
assert len(by_id)==443
for r in inv:
    current=by_id[r['checkpoint_id']]
    q=ts.fromisoformat(r['crowd_observed_at_utc'])
    t=ts.fromisoformat(r['as_of_utc'])
    eligible=[x for x in facts if x['event_key']==r['event_key'] and
              ts.fromisoformat(x['published_by'])<q and
              ts.fromisoformat(x['published_by'])<=t-timedelta(hours=24)]
    assert Counter(map(str,eligible))==Counter(map(str,current['supplement']))
    if current['previous']:
        before=by_id[current['previous']]['supplement']
        assert all(x in eligible for x in before)
        assert len(eligible)-len(before)==current['new_releases']
    else:
        assert not current['new_releases']
polls={x['event_key'] for f in ('polls2','elections') for x in records(f+'/facts.jsonl')}
for field in ('supplement','new_releases','changed_series'):
    g=[r for r in rows if r[field]]
    print(field,len(g),'polling',sum(r['checkpoint_id'].rsplit('@',1)[0] in polls for r in g))
print('After-first intervals',sum(bool(r['previous']) for r in rows))
