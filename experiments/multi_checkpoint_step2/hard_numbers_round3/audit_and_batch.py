"""Audit round-2 hard numbers and build gated forecaster batches.

Leak rule (same as round 1, build_cp_hard_numbers.py): keep a data point only if published before the
row's cutoff date (crowd_observed_at_utc), or on that day when its note says it precedes the cutoff.
Gatherer "notes" are always dropped; the summary is kept only if no point was dropped.
Batches: ~25 rows each, random assignment (seed 11), sorted by forecast date inside a batch.

python -X utf8 audit_and_batch.py RAW_HARD_NUMBERS_JSONL
"""
import html
import json
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main(raw_path):
    rows = {}
    for name in ('rows.jsonl', 'rows_wiki.jsonl'):
        if os.path.exists(os.path.join(HERE, name)):
            for l in open(os.path.join(HERE, name), encoding='utf-8'):
                rows[json.loads(l)['id']] = json.loads(l)
    raw = {}
    for line in open(raw_path, encoding='utf-8'):
        if line.strip():
            r = json.loads(html.unescape(line))
            raw[r['id']] = r
    stats = dict(rows=len(rows), gathered=len(raw), points=0, kept=0, summaries_dropped=0, empty=0)
    audited = {}
    for rid, row in rows.items():
        r = raw.get(rid, {'data': []})
        cday = row['crowd_observed_at_utc'][:10]
        keep = []
        for d in r.get('data') or []:
            stats['points'] += 1
            pub = str(d.get('published') or '')[:10]
            if pub and (pub < cday or (pub == cday and 'precedes' in (d.get('note') or ''))):
                keep.append({k: d[k] for k in ('series', 'source', 'value', 'unit', 'observed', 'published', 'note') if k in d})
        stats['kept'] += len(keep)
        rec = {'data_points': keep}
        if keep and len(keep) == len(r.get('data') or []) and r.get('summary'):
            rec['summary'] = r['summary']
        elif keep:
            stats['summaries_dropped'] += 1
        if not keep:
            stats['empty'] += 1
        audited[rid] = rec if keep else None
    with open(os.path.join(HERE, 'hard_numbers_audited.jsonl'), 'w', encoding='utf-8') as f:
        for rid in sorted(audited):
            f.write(json.dumps({'id': rid, 'hard_numbers': audited[rid]}, ensure_ascii=False) + '\n')
    ids = sorted(rows)
    random.Random(11).shuffle(ids)
    nb = max(1, round(len(ids) / 25))
    batches = [[] for _ in range(nb)]
    for k, rid in enumerate(ids):
        row = rows[rid]
        batches[k % nb].append({'id': rid, 'forecast_as_of_utc': row['as_of_utc'],
                                'crowd_probability_yes': row['crowd_probability'],
                                'crowd_observed_at_utc': row['crowd_observed_at_utc'],
                                'input': row['input'], 'hard_numbers': audited[rid]})
    bdir = os.path.join(HERE, 'batches')
    os.makedirs(bdir, exist_ok=True)
    for k, b in enumerate(batches, 1):
        b.sort(key=lambda r: (r['forecast_as_of_utc'], r['id']))
        with open(os.path.join(bdir, 'batch_%02d.jsonl' % k), 'w', encoding='utf-8') as f:
            for r in b:
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
    stats['batches'] = [len(b) for b in batches]
    print(stats)


if __name__ == '__main__':
    main(sys.argv[1])
