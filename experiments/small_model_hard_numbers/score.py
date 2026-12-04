"""Scores the small-model hard-number test. Written and committed before any model output existed (Dec 3 2026).

For each model in outputs/: the forecast for a row and arm is the log-odds mean of its parsed answers, clipped to
[0.005, 0.995]; a row with no parsed answer keeps the crowd.

Pre-registered primary comparisons, all 550 rows, event-weighted Brier with a family bootstrap (4,000 draws):
  1. with_hn minus no_hn   (does the model gain from the hard numbers?)
  2. with_hn minus crowd   (does the model with hard numbers beat the crowd?)
Secondary: no_hn minus crowd; the halfway rule (log-odds average of model and crowd) for each arm; the same by
round (1, 2, 3), split (train, test), group, and on rows dated after the model's pinned revision (the weights
cannot know those outcomes); answer errors and cut-offs; how often moves of 2+ points went the right way.
Reference: the blinded Claude forecasters' hard-number forecasts on the same rows.

python -X utf8 score.py [OUTPUTS_DIR]   (default outputs/; scores every model under it, writes score.json
                                        or score_<dir>.json)
"""
import collections
import glob
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
STEP2 = os.path.join(HERE, '..', 'multi_checkpoint_step2')
sys.path.insert(0, os.path.join(HERE, '..', 'multi_checkpoint_step1'))
import run_step1 as s1  # noqa: E402

LO, HI = 0.005, 0.995


def jsonl(path):
    return [json.loads(l) for l in open(path, encoding='utf-8') if l.strip()]


def labels(meta):
    by_cp = {r['checkpoint_id']: r['y'] for r in s1.load_rows()}
    lab3 = json.loads(subprocess.run(
        ['git', 'show', '8cf54e8:training_data/multi_checkpoint_v1/expansion_labels_DO_NOT_PROMPT.json'],
        cwd=ROOT, capture_output=True, text=True, check=True, encoding='utf-8').stdout)
    out = {}
    for m in meta:
        if m['round'] in (1, 2):
            out[m['id']] = by_cp[m['checkpoint_id']]
        else:
            L = lab3[m['event_key']]
            yes = float(L['outcome_prices'][L['outcomes'].index('Yes')])
            assert yes in (0.0, 1.0), m['event_key']
            out[m['id']] = int(yes)
    return out


def claude_forecasts():
    out = {}
    for r in jsonl(os.path.join(STEP2, 'hard_numbers_inputs', 'hard_numbers_forecasts.jsonl')):
        out[r['id']] = float(r['probability'])
    for sub in ('hard_numbers_round2', 'hard_numbers_round3'):
        for p in sorted(glob.glob(os.path.join(STEP2, sub, 'forecasts', 'batch_*.jsonl'))):
            for r in jsonl(p):
                out[r['id']] = float(r['probability'])
    return out


def aggregate(samples, crowd):
    valid = [s['probability'] for s in samples if s['probability'] is not None]
    if not valid:
        return crowd, 0
    v = np.clip(np.array(valid, dtype=float), LO, HI)
    return float(s1.sigmoid(np.mean(np.log(v / (1 - v))))), len(valid)


def direction(rr, p):
    crowd = np.array([r['p'] for r in rr]); y = np.array([r['y'] for r in rr])
    up, down = p - crowd >= 0.02, crowd - p >= 0.02
    moved = up | down
    if not moved.any():
        return dict(moved=0)
    right = np.where(up, y == 1, y == 0)[moved]
    implied = np.where(up, crowd, 1 - crowd)[moved]
    return dict(moved=int(moved.sum()), up=int(up.sum()), down=int(down.sum()),
                right_share=float(right.mean()), crowd_implied=float(implied.mean()),
                mean_abs_move=float(np.abs(p - crowd).mean()))


def block(rr, preds):
    """preds: name -> array aligned with rr. Brier for each, and bootstraps of the pre-registered contrasts."""
    if not rr:
        return None
    c = collections.Counter(r['event'] for r in rr)
    for r in rr:
        r['n_cp'] = c[r['event']]
    crowd = np.array([r['p'] for r in rr])
    out = dict(n=len(rr), events=len(c), families=len({r['family'] for r in rr}),
               brier={k: s1.ev_brier(rr, v) for k, v in preds.items()})
    out['brier']['crowd'] = s1.ev_brier(rr, crowd)
    out['with_hn_vs_no_hn'] = s1.family_bootstrap(rr, preds['with_hn'], preds['no_hn'])
    for k in ('with_hn', 'no_hn', 'with_hn_halfway', 'no_hn_halfway', 'claude_hn'):
        if k in preds:
            out[f'{k}_vs_crowd'] = s1.family_bootstrap(rr, preds[k], crowd)
    out['direction'] = {k: direction(rr, preds[k]) for k in ('with_hn', 'no_hn')}
    return out


def score_model(run_dir, inputs, meta, y, claude):
    info = json.load(open(os.path.join(run_dir, 'run_info.json'), encoding='utf-8'))
    recs = {}
    for r in jsonl(os.path.join(run_dir, 'forecasts.jsonl')):
        recs[(r['id'], r['arm'])] = r
    ids = [i for i in sorted(inputs) if (i, 'with_hn') in recs and (i, 'no_hn') in recs]
    errors = {a: collections.Counter() for a in ('with_hn', 'no_hn')}
    tokens = {a: [] for a in errors}
    rows, f = [], {a: [] for a in errors}
    for i in ids:
        m = meta[i]
        crowd = inputs[i]['crowd_probability_yes']
        rows.append(dict(id=i, event=m['event_key'], family=m['family'], domain=m['domain'], split=m['split'],
                         position=m['position'], of=m['of'],
                         round=m['round'], group=m['group'], y=y[i], p=crowd, L=s1.logit(crowd),
                         as_of=inputs[i]['forecast_as_of_utc'][:10]))
        for a in errors:
            p, _ = aggregate(recs[(i, a)]['samples'], crowd)
            f[a].append(p)
            for s in recs[(i, a)]['samples']:
                errors[a][s['error'] or 'ok'] += 1
                tokens[a].append(s['tokens'])
    preds = {a: np.array(v) for a, v in f.items()}
    L = np.array([r['L'] for r in rows])
    for a in ('with_hn', 'no_hn'):
        preds[f'{a}_halfway'] = s1.sigmoid((L + np.array([s1.logit(x) for x in preds[a]])) / 2)
    if all(r['id'] in claude for r in rows):
        preds['claude_hn'] = np.array([claude[r['id']] for r in rows])

    def sub(sel):
        idx = [k for k, r in enumerate(rows) if sel(r)]
        return block([dict(rows[k]) for k in idx], {k: v[idx] for k, v in preds.items()})

    out = dict(model=info['model'], revision_date=info['revision_date'], k=info['k'], rows_scored=len(rows),
               answers={a: dict(errors[a]) for a in errors},
               tokens_median={a: int(np.median(tokens[a])) for a in tokens if tokens[a]},
               all=sub(lambda r: True))
    out['by_round'] = {str(k): sub(lambda r, k=k: r['round'] == k) for k in (1, 2, 3)}
    out['by_split'] = {k: sub(lambda r, k=k: r['split'] == k) for k in ('train', 'test')}
    out['by_group'] = {g: sub(lambda r, g=g: r['group'] == g) for g in sorted({r['group'] for r in rows})}
    out['after_revision'] = sub(lambda r: r['as_of'] > info['revision_date'])
    return out


def fmt(b):
    return f"{b['diff']:+.4f} [{b['ci95'][0]:+.4f}, {b['ci95'][1]:+.4f}] {b['share_a_better']:.0%}"


def main():
    inputs = {r['id']: r for r in jsonl(os.path.join(HERE, 'inputs.jsonl'))}
    meta = {r['id']: r for r in jsonl(os.path.join(HERE, 'meta.jsonl'))}
    y = labels(meta.values())
    claude = claude_forecasts()
    res = {}
    odir = sys.argv[1] if len(sys.argv) > 1 else 'outputs'
    for run_dir in sorted(glob.glob(os.path.join(HERE, odir, '*'))):
        if not os.path.exists(os.path.join(run_dir, 'forecasts.jsonl')):
            continue
        r = res[os.path.basename(run_dir)] = score_model(run_dir, inputs, meta, y, claude)
        a = r['all']
        if 'mode' in json.load(open(os.path.join(run_dir, 'run_info.json'), encoding='utf-8')):
            r['model'] = os.path.basename(run_dir)
        print(f"\n{r['model']} (revision {r['revision_date']}, k={r['k']}): {r['rows_scored']} rows, "
              f"{a['events']} events; answers {r['answers']}; median tokens {r['tokens_median']}")
        print('  Brier ' + ', '.join(f'{k} {v:.4f}' for k, v in a['brier'].items()))
        print('  with_hn - no_hn   ', fmt(a['with_hn_vs_no_hn']))
        for k in ('with_hn', 'no_hn', 'with_hn_halfway', 'claude_hn'):
            if f'{k}_vs_crowd' in a:
                print(f'  {k + " - crowd":<19}', fmt(a[f'{k}_vs_crowd']))
        for name, blk in [(f'round {k}', v) for k, v in r['by_round'].items()] + \
                         [(k, v) for k, v in r['by_split'].items()] + [('after revision', r['after_revision'])]:
            if blk:
                print(f"  {name:<15} n={blk['n']:<4} with-no {fmt(blk['with_hn_vs_no_hn'])} | with-crowd "
                      f"{fmt(blk['with_hn_vs_crowd'])}")
    name = 'score.json' if odir == 'outputs' else f'score_{os.path.basename(odir.rstrip("/"))}.json'
    json.dump(res, open(os.path.join(HERE, name), 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    main()
