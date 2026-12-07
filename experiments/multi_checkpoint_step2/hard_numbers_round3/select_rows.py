"""Round 3 (fresh holdout): the 28 central-bank expansion events added by the timelines thread
(commit 8cf54e8, expansion_events.json events with no Wikipedia anchors). Every checkpoint of each event.
Input text is taken from full/checkpoints.jsonl at 8cf54e8 where the event has timeline entries; otherwise
it is built in the same format with an empty timeline. Writes rows.jsonl and row_list.txt (for gatherers).
"""
import ast
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
COMMIT = '8cf54e8'


def main():
    ev = json.load(open(os.path.join(HERE, 'expansion_events_8cf54e8.json'), encoding='utf-8'))['events']
    cb = [e for e in ev if not e.get('anchors')]
    cps_txt = subprocess.run(['git', 'show', COMMIT + ':training_data/multi_checkpoint_v1/full/checkpoints.jsonl'],
                             cwd=HERE, capture_output=True, text=True, check=True).stdout
    have = {}
    for line in cps_txt.splitlines():
        c = json.loads(line)
        have[c['checkpoint_id']] = c
    rows, k = [], 0
    for e in cb:
        cps = e['checkpoints'] if isinstance(e['checkpoints'], list) else ast.literal_eval(e['checkpoints'])
        for pos, c in enumerate(sorted(cps, key=lambda c: c['as_of_utc']), 1):
            cid = '%s@%s' % (e['event_key'], c['as_of_utc'][:10].replace('-', ''))
            k += 1
            if cid in have:
                inp = have[cid]['input']
            else:
                inp = ('Question: %s\n\nResolution criteria: %s\n\nTimeline (oldest first):\n- (no dated entries available)\n\n'
                       'As of %s, the crowd probability is %.3f.' % (e['question'], e['rules_primary'], c['as_of_utc'][:10],
                                                                     float(c['crowd_probability'])))
            rows.append(dict(id='c%03d' % k, checkpoint_id=cid, event_key=e['event_key'], family=e['family'],
                             domain=e['domain'], split=e['split'], position=pos, of=len(cps), as_of_utc=c['as_of_utc'],
                             crowd_probability=float(c['crowd_probability']),
                             crowd_observed_at_utc=c['crowd_observed_at_utc'], input=inp, question=e['question'],
                             has_timeline=cid in have))
    with open(os.path.join(HERE, 'rows.jsonl'), 'w', encoding='utf-8') as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    with open(os.path.join(HERE, 'row_list.txt'), 'w', encoding='utf-8') as f:
        cur = None
        for r in rows:
            if r['event_key'] != cur:
                cur = r['event_key']
                f.write('\n# %s\n' % r['question'])
            f.write('%s | %s\n' % (r['id'], r['crowd_observed_at_utc'][:16]))
    print(len(rows), sum(r['has_timeline'] for r in rows))


if __name__ == '__main__':
    main()
