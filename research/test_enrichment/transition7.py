"""Audit the timing of updates independently of forecasts and resolutions."""
import csv
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
stamp = datetime.fromisoformat


def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def transitions(path):
    event, = read(path)
    entries = {x['entry_id']: x for x in read(path.with_name(path.name.replace('events', 'timeline')))}
    rows = read(path.with_name(path.name.replace('events', 'checkpoints')))
    for prev, row in zip(rows, rows[1:]):
        cutoff = stamp(row['as_of_utc'])
        quote = stamp(row['crowd_observed_at_utc'])
        assert cutoff < stamp(event['decisive_bound_utc'])
        ids = set(prev['visible_entry_ids'])
        seen = {entries[k]['raw_source_sha256'] for k in ids}
        fresh = [entries[k] for k in row['visible_entry_ids'] if k not in ids]
        distinct = [x for x in fresh if x['raw_source_sha256'] not in seen]
        assert all(stamp(x['available_by_utc']) < quote for x in fresh)
        after = [x for x in fresh if stamp(x['available_by_utc']) > stamp(prev['as_of_utc'])]
        # Delay availability by another day and preserve the original one-day buffer.
        robust = [x for x in after if stamp(x['available_by_utc']) + timedelta(days=1) < quote
                  and stamp(x['available_by_utc']) + timedelta(days=2) <= cutoff]
        yield dict(checkpoint=row['checkpoint_id'], prior=prev['checkpoint_id'],
                   added=len(fresh), new_source_files=len({x['raw_source_sha256'] for x in distinct}),
                   after_prior=len(after), after_prior_with_digit=sum(bool(re.search(r'\d', x['text'])) for x in after),
                   retained_after_delay=len(robust), quote_age_hours=round((cutoff-quote).total_seconds()/3600, 3),
                   spread_pp=round(100*(row['yes_ask']-row['yes_bid']), 6),
                   boundary_side=int(row['yes_bid']==0 or row['yes_ask']==1))


if __name__ == '__main__':
    rows = [r for path in sorted(ROOT.glob('*/*events.jsonl')) for r in transitions(path)]
    assert len({r['checkpoint'] for r in rows}) == len(rows)
    with (ROOT/'transition7.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), 'updates')
    for k in list(rows[0])[2:]:
        print(k, sum(r[k]>0 for r in rows), 'positive, max', max(r[k] for r in rows))
