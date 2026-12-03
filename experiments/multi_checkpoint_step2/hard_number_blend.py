"""Step 2B: learn how much to trust the hard-number forecasts.

Inputs (copied from branch claude/project-thread-ai1ufp,
experiments/crowd_mistakes/checkpoints/): checkpoint_key.json maps row ids to
checkpoint ids; hard_numbers_forecasts.jsonl holds the blinded forecaster's
probability for each of the 84 numeric checkpoint rows (17 events), made from
hard numbers published before the checkpoint.

Model: logit p = logit crowd + w * (logit hard_numbers - logit crowd) + b,
ridge-penalised toward w = 0, b = 0 (the crowd). w = 1, b = 0 is
"use the hard-number forecast". Fit on train rows, scored once on test rows;
also leave-one-family-out over all 84 rows.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'multi_checkpoint_step1'))
import run_step1 as s1  # noqa: E402

LAMBDAS = [0.1, 0.3, 1, 3, 10, 30, 100]


def load():
    key = json.load(open(os.path.join(HERE, 'hard_numbers_inputs/checkpoint_key.json'), encoding='utf-8'))
    hn = {}
    for line in open(os.path.join(HERE, 'hard_numbers_inputs/hard_numbers_forecasts.jsonl'), encoding='utf-8'):
        r = json.loads(line)
        hn[key[r['id']]['checkpoint_id']] = float(r['probability'])
    rows = [r for r in s1.load_rows() if r['checkpoint_id'] in hn]
    for r in rows:
        r['hn'] = hn[r['checkpoint_id']]
        r['gap'] = s1.logit(r['hn']) - r['L']
    # n_cp within this subset
    import collections
    c = collections.Counter(r['event'] for r in rows)
    for r in rows:
        r['n_cp'] = c[r['event']]
    return rows


def fit(train, lam):
    X = np.array([[1.0, r['gap']] for r in train])
    y = np.array([r['y'] for r in train], float)
    off = np.array([r['L'] for r in train])
    return s1.fit_offset_logistic(X, y, off, s1.train_weights(train), lam)


def pred(theta, rows):
    return s1.sigmoid(np.array([r['L'] + theta[0] + theta[1] * r['gap'] for r in rows]))


def choose_lambda(rows):
    best = None
    for lam in LAMBDAS:
        pr = s1.lofo(rows, lambda tr, te: pred(fit(tr, lam), te))
        s = s1.ev_brier(rows, pr)
        if best is None or s < best[0]:
            best = (s, lam, pr)
    return best


def summary(rows, p):
    s = s1.scores(rows, p)
    return {k: s[k] for k in ('overall', 'event_weighted', 'family_weighted', 'n_checkpoints', 'n_events', 'n_families')}


def main():
    rows = load()
    train = [r for r in rows if r['split'] != 'test']
    test = [r for r in rows if r['split'] == 'test']
    out = {}
    crowd = lambda rr: np.array([r['p'] for r in rr])
    hnp = lambda rr: np.array([r['hn'] for r in rr])
    half = lambda rr: s1.sigmoid(np.array([r['L'] + 0.5 * r['gap'] for r in rr]))

    # train -> test, penalty picked by LOFO within train
    _, lam, _ = choose_lambda(train)
    theta = fit(train, lam)
    out['train_to_test'] = dict(lambda_=lam, b=float(theta[0]), w=float(theta[1]), scores={
        'crowd': summary(test, crowd(test)), 'hard_numbers': summary(test, hnp(test)),
        'halfway': summary(test, half(test)), 'learned_blend': summary(test, pred(theta, test))},
        boot={'learned_vs_crowd': s1.family_bootstrap(test, pred(theta, test), crowd(test)),
              'hard_numbers_vs_crowd': s1.family_bootstrap(test, hnp(test), crowd(test)),
              'halfway_vs_crowd': s1.family_bootstrap(test, half(test), crowd(test))})
    # LOFO across all 84 rows
    s, lam_all, pr = choose_lambda(rows)
    theta_all = fit(rows, lam_all)
    out['lofo_all'] = dict(lambda_=lam_all, b_full=float(theta_all[0]), w_full=float(theta_all[1]), scores={
        'crowd': summary(rows, crowd(rows)), 'hard_numbers': summary(rows, hnp(rows)),
        'halfway': summary(rows, half(rows)), 'learned_blend': summary(rows, pr)},
        boot={'learned_vs_crowd': s1.family_bootstrap(rows, pr, crowd(rows)),
              'hard_numbers_vs_crowd': s1.family_bootstrap(rows, hnp(rows), crowd(rows)),
              'halfway_vs_crowd': s1.family_bootstrap(rows, half(rows), crowd(rows))})
    json.dump(out, open(os.path.join(HERE, 'hard_number_blend_results.json'), 'w'), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
