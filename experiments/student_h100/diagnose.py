"""CPU-only validation audit. No model loading."""
import csv
import hashlib
import json
from validate import DATA, HERE, ROOT, OUT, load_rows, references, score, save
import numpy as np


def verify(report):
    with (HERE/'job784/results.csv').open() as stream:
        for row in csv.DictReader(stream):
            group = report[row['domain']]
            for k in ('checkpoints', 'families'):
                assert group[k] == int(row[k])
            for k, count in group['parsed'].items():
                assert count == int(row[k+'_parsed'])
            result = group[row['weight']]
            for k, val in result['brier'].items():
                assert abs(val-float(row[k])) <= 5.01e-7, (k, val)
            for k, vals in result['student_gain_95'].items():
                for prefix, val in zip(('gain_', 'lo_', 'hi_'), vals):
                    assert abs(val-float(row[prefix+k])) <= 5.01e-7


def collect(rows):
    directory = ROOT/'27b-full-v1'
    preds = references(rows, directory)
    for arm in ('base', 'student'):
        for i in range(0, len(rows), 16):
            batch = json.loads((OUT/f'{arm}-{i}.json').read_text())
            assert [x['id'] for x in batch] == [r['checkpoint_id'] for r in rows[i:i+16]]
            for item in batch:
                preds[item['id']][arm] = item['probability']
    verify(score(rows, preds))
    labels = json.loads((HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    records = []
    for row in rows:
        key = row['checkpoint_id']
        t = json.loads((directory/(hashlib.sha256(key.encode()).hexdigest()+'.json')).read_text())
        records.append(dict(id=key, family=row['family'], domain=row['domain'],
                            evidence=row['evidence_class'], y=labels[row['event_key']],
                            forced=t['forced'], answer=t['answer'], **preds[key]))
    return records


def analyze(records):
    def summary(group):
        c = np.array([r['crowd'] for r in group])
        y = np.array([r['y'] for r in group])
        result = {'n': len(group)}
        for name in ('base','student','codex','q27'):
            p = np.array([r[name] if r[name] is not None else r['crowd'] for r in group])
            gain = (c-y)**2-(p-y)**2
            result[name] = dict(up=int(sum(p>c)), down=int(sum(p<c)), unchanged=int(sum(p==c)),
                helped=int(sum(gain>0)), hurt=int(sum(gain<0)), mean_abs_pp=100*abs(p-c).mean(),
                gain=gain.mean(), total_gain=gain.sum())
        return result

    report = {'all': summary(records)}
    for field in ('domain','family','forced','evidence'):
        report[field] = {str(v): summary([r for r in records if r[field]==v])
                         for v in sorted({r[field] for r in records})}
    families = report['family']
    for fam, group in families.items():
        for name in ('student','q27','base','codex'):
            group[name]['omit_checkpoint_gain'] = (report['all'][name]['total_gain']-
                group[name]['total_gain'])/(len(records)-group['n'])
            group[name]['omit_family_gain'] = np.mean([b[name]['gain'] for f,b in families.items() if f!=fam])
    report['worst_q27_ids'] = [r['id'] for r in sorted(records,
        key=lambda r:(r['q27']-r['y'])**2-(r['crowd']-r['y'])**2, reverse=True)[:20]]
    return report


if __name__ == '__main__':
    records = collect(load_rows(DATA/'inputs.jsonl.gz','validation'))
    report = analyze(records)
    save(OUT/'audit.json', report)
    save(OUT/'validation-records.json', records)
    print('Job 784 verified. All 499 validation IDs and six score tables matched.')
    print(json.dumps(report['all'], indent=2))
