"""Round 3b: numeric Wikipedia-based expansion events (timelines thread commit 990dc79), same numeric rule
as round 2 (published number vs threshold, or a leaderboard rank; IPO/launch/deal questions excluded):
Tesla Q1 and Q2 2026 deliveries, LMArena leader end of March and end of June 2026.
Appends rows w001.. to rows_wiki.jsonl; inputs from full/checkpoints.jsonl at 990dc79.
"""
import ast
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
COMMIT = '990dc79'
FAMILIES = ('tesla-deliveries-q1-2026', 'tesla-deliveries-q2-2026', 'lmarena-leader-march-2026', 'lmarena-leader-june-2026')


def main():
    ev = json.load(open(os.path.join(HERE, 'expansion_events_990dc79.json'), encoding='utf-8'))['events']
    pick = [e for e in ev if e['family'] in FAMILIES and e.get('anchors')]
    txt = subprocess.run(['git', 'show', COMMIT + ':training_data/multi_checkpoint_v1/full/checkpoints.jsonl'],
                         cwd=HERE, capture_output=True, text=True, check=True).stdout
    have = {}
    for line in txt.splitlines():
        c = json.loads(line)
        have[c['checkpoint_id']] = c
    rows, k = [], 0
    for e in pick:
        cps = e['checkpoints'] if isinstance(e['checkpoints'], list) else ast.literal_eval(e['checkpoints'])
        for pos, c in enumerate(sorted(cps, key=lambda c: c['as_of_utc']), 1):
            cid = '%s@%s' % (e['event_key'], c['as_of_utc'][:10].replace('-', ''))
            if cid not in have:
                raise SystemExit('missing checkpoint row ' + cid)
            k += 1
            rows.append(dict(id='w%03d' % k, checkpoint_id=cid, event_key=e['event_key'], family=e['family'],
                             domain=e['domain'], split=e['split'], position=pos, of=len(cps), as_of_utc=c['as_of_utc'],
                             crowd_probability=float(c['crowd_probability']), crowd_observed_at_utc=c['crowd_observed_at_utc'],
                             input=have[cid]['input'], question=e['question'], has_timeline=True))
    with open(os.path.join(HERE, 'rows_wiki.jsonl'), 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    for r in rows:
        print(r['id'], r['crowd_observed_at_utc'][:16], r['question'][:80])


if __name__ == '__main__':
    main()
