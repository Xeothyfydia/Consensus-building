"""E18. Political quote response from frozen 784/785 batches, CPU only.
Extreme = at least 50 percentage points across any two available answers.
Brier gain uses original forecasts only, with crowd fallback on parse failure.
"""
import json
import re
from statistics import mean, median
from paired_effects import DATA, HERE, OUT, DEST, load_rows, read_arm, save


def measure(p, crowd, y, down, original, up):
    span = min(1., p+.05) - max(0., p-.05)
    valid = [x for x in (down, original, up) if x is not None]
    return dict(down=down, original=original, up=up, response=(up-down)/span,
                opposite=up < down, extreme=max(valid)-min(valid) >= .5,
                gain=(crowd-y)**2-((crowd if original is None else original)-y)**2)


def summarize(group):
    return dict(n=len(group), missing=sum(x['original'] is None for x in group),
                mean=mean(x['response'] for x in group),
                median=median(x['response'] for x in group),
                opposite_fraction=mean(x['opposite'] for x in group),
                extreme=sum(x['extreme'] for x in group),
                total_gain=sum(x['gain'] for x in group),
                extreme_gain=sum(x['gain'] for x in group if x['extreme']),
                opposite_gain=sum(x['gain'] for x in group if x['opposite']))


def main():
    rows = load_rows(DATA/'inputs.jsonl.gz', 'validation')
    labels = json.loads((HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    models = ('base', 'student')
    arms = {m: [read_arm(path, m, rows) for path in (DEST/'down', OUT, DEST/'up')]
            for m in models}
    records = []
    for i, r in enumerate(rows):
        if r['domain'] != 'political':
            continue
        key = r['checkpoint_id']
        text = r['messages'][1]['content']
        p = float(re.search(r'The crowd probability for Yes is (0\.\d+)', text)[1])
        c = r['crowd_probability']
        item = dict(id=key, family=r['family'], evidence=r['evidence_class'],
                    question=text.split('Question: ', 1)[-1].splitlines()[0],
                    quote=p, clipped=p < .05 or p > .95, batch=i//16*16)
        for m in models:
            item[m] = measure(p, c, labels[r['event_key']], *(a[key] for a in arms[m]))
        records.append(item)
    assert len(records) == len({r['id'] for r in records}) == 323
    gap = mean(r['student']['response']-r['base']['response'] for r in records)
    assert abs(gap-.45010) < .00001, gap
    brazil, iran = 'brazil-elections-2026', 'us-iran-israel-2026'
    groups = {'all': records, 'timeline': [r for r in records if r['evidence']=='timeline_only'],
              'clipped': [r for r in records if r['clipped']],
              'unclipped': [r for r in records if not r['clipped']],
              'no extreme either': [r for r in records if not any(r[m]['extreme'] for m in models)],
              'other families': [r for r in records if r['family'] not in (brazil, iran)]}
    for family in (brazil, iran):
        groups[family] = [r for r in records if r['family']==family]
        groups['without '+family] = [r for r in records if r['family']!=family]
    summary = {}
    print('Group | N | base / student: mean, median, opposite %, extreme count, summed gain, extreme gain')
    for name, group in groups.items():
        if not group:
            continue
        summary[name] = {m:summarize([r[m] for r in group]) for m in models}
        print(name, len(group), *["| {mean:+.3f} {median:+.3f} {opposite_fraction:.1%} "
                                  "{extreme} {total_gain:+.4f} {extreme_gain:+.4f}".format(**s)
                                  for s in summary[name].values()])
    for m in models:
        print(m, 'lowest responses: down / original / up')
        for r in sorted(records, key=lambda r:r[m]['response'])[:3]:
            print(*(r[m][k] for k in ('down','original','up')), r['question'][:100], r['id'][-8:])
    path = DEST/'political-reversals-v1.json'
    save(path, dict(groups=summary, records=records))
    print(path)


if __name__ == '__main__':
    main()
