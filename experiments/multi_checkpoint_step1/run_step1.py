"""Step 1 low-compute models for the multi-checkpoint dataset.

No text and no GPU. Every model starts from the crowd's log-odds and learns a
small, ridge-penalised correction from facts known at the checkpoint:
crowd price, how the crowd moved at this event's earlier checkpoints,
platform, how many timeline entries are visible, domain and (in some models)
time left until the decisive bound.

Model choice uses leave-one-family-out cross-validation on train + validation.
The frozen test split is scored once with the chosen settings.

Run:  python -X utf8 experiments/multi_checkpoint_step1/run_step1.py
Needs numpy; scikit-learn is optional (only for the small GBM cross-check).
Works on Python 3.8.
"""
import argparse
import collections
import datetime as dt
import json
import math
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECKPOINTS = os.path.join(ROOT, 'training_data/multi_checkpoint_v1/full/checkpoints.jsonl')
REVIEWS = os.path.join(ROOT, 'training_data/simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json')
OUT_DIR = os.path.dirname(os.path.abspath(__file__))
CLIP = 0.01
LAMBDAS = [1, 3, 10, 30, 100, 300, 1000, 3000, 10000]


def utc(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))


def logit(p):
    p = min(max(p, CLIP), 1 - CLIP)
    return math.log(p / (1 - p))


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


# ---------------------------------------------------------------- data

def load_rows():
    reviews = {r['event_key']: r for r in json.load(open(REVIEWS, encoding='utf-8'))}
    raw = [json.loads(l) for l in open(CHECKPOINTS, encoding='utf-8')]
    by_event = collections.defaultdict(list)
    for r in raw:
        by_event[r['event_key']].append(r)
    rows = []
    for key, cps in by_event.items():
        cps.sort(key=lambda r: r['position'])
        rev = reviews[key]
        bound = utc(rev['forecast_stop_exclusive_utc'])
        usable = sum(len(c['visible_entry_ids']) >= 5 for c in cps) >= 3
        history = []
        prev_entries = 0
        for c in cps:
            L = logit(c['crowd_probability'])
            as_of = utc(c['as_of_utc'])
            n_entries = len(c['visible_entry_ids'])
            moves = np.diff(history + [L]) if history else np.array([])
            rows.append(dict(
                checkpoint_id=c['checkpoint_id'], event=key, family=c['family'],
                domain=c['domain'], split=c['split'], position=c['position'], of=c['of'],
                platform=key.split(':')[0], usable=usable, y=int(rev['label']),
                p=c['crowd_probability'], L=L,
                d_prev=(L - history[-1]) if history else 0.0,
                d_first=(L - history[0]) if history else 0.0,
                vol=float(np.mean(np.abs(moves))) if len(moves) else 0.0,
                first=0.0 if history else 1.0,
                log_days_left=math.log1p(max((bound - as_of).total_seconds() / 86400, 0)),
                stale_days=(as_of - utc(c['crowd_observed_at_utc'])).total_seconds() / 86400,
                log_entries=math.log1p(n_entries),
                log_new_entries=math.log1p(max(n_entries - prev_entries, 0)),
            ))
            history.append(L)
            prev_entries = n_entries
    counts = collections.Counter(r['event'] for r in rows)
    for r in rows:
        r['n_cp'] = counts[r['event']]
    return rows


# feature sets: (name, columns). Each column is a function of the row.
def feats(name):
    pol = lambda r: 1.0 if r['domain'] == 'political' else 0.0
    base = [('const', lambda r: 1.0), ('L', lambda r: r['L'])]
    horizon = [('h', lambda r: r['log_days_left']), ('L*h', lambda r: r['L'] * r['log_days_left'])]
    path = [('d_prev', lambda r: r['d_prev']), ('d_first', lambda r: r['d_first']),
            ('vol', lambda r: r['vol']), ('first', lambda r: r['first'])]
    context = [('kalshi', lambda r: 1.0 if r['platform'] == 'kalshi' else 0.0),
               ('manifold', lambda r: 1.0 if r['platform'] == 'manifold' else 0.0),
               ('political', pol), ('L*political', lambda r: r['L'] * pol(r)),
               ('log_entries', lambda r: r['log_entries']),
               ('log_new_entries', lambda r: r['log_new_entries']),
               ('stale_days', lambda r: min(r['stale_days'], 7.0))]
    return {
        'platt': base,
        'horizon_platt': base + horizon,
        'path_no_horizon': base + path + context,
        'path_full': base + horizon + path + context,
        'horizon_only_leak_check': [('const', lambda r: 1.0)] + horizon[:1],
    }[name]


MODELS = ['platt', 'horizon_platt', 'path_no_horizon', 'path_full']


def design(rows, cols, mu=None, sd=None):
    X = np.array([[f(r) for _, f in cols] for r in rows], dtype=float)
    if mu is None:
        mu = X.mean(0)
        sd = X.std(0)
        mu[0], sd[0] = 0.0, 1.0  # keep the constant
        sd[sd == 0] = 1.0
    return (X - mu) / sd, mu, sd


def train_weights(rows):
    """Each event counts once; big families are down-weighted by sqrt(events)."""
    fam_events = collections.defaultdict(set)
    for r in rows:
        fam_events[r['family']].add(r['event'])
    w = np.array([1.0 / r['n_cp'] / math.sqrt(len(fam_events[r['family']])) for r in rows])
    return w / w.mean()


def fit_offset_logistic(X, y, offset, w, lam):
    """Ridge logistic: logit P(y) = offset + X @ theta; penalty lam/2*|theta|^2.
    Shrinking theta to 0 means falling back to the crowd (offset)."""
    theta = np.zeros(X.shape[1])
    n = w.sum()
    for _ in range(100):
        p = sigmoid(offset + X @ theta)
        g = X.T @ (w * (p - y)) / n + lam / n * theta
        H = (X * (w * p * (1 - p))[:, None]).T @ X / n + lam / n * np.eye(X.shape[1])
        step = np.linalg.solve(H, g)
        theta -= step
        if np.abs(step).max() < 1e-8:
            break
    return theta


def predict(train_rows, test_rows, model, lam):
    cols = feats(model)
    Xtr, mu, sd = design(train_rows, cols)
    Xte, _, _ = design(test_rows, cols, mu, sd)
    off_tr = np.array([r['L'] for r in train_rows]) if model != 'horizon_only_leak_check' else np.zeros(len(train_rows))
    off_te = np.array([r['L'] for r in test_rows]) if model != 'horizon_only_leak_check' else np.zeros(len(test_rows))
    y = np.array([r['y'] for r in train_rows], dtype=float)
    theta = fit_offset_logistic(Xtr, y, off_tr, train_weights(train_rows), lam)
    return sigmoid(off_te + Xte @ theta), dict(zip([c for c, _ in cols], theta.round(4).tolist()))


def predict_gbm(train_rows, test_rows):
    from sklearn.ensemble import GradientBoostingClassifier
    cols = feats('path_full')
    Xtr, mu, sd = design(train_rows, cols)
    Xte, _, _ = design(test_rows, cols, mu, sd)
    y = np.array([r['y'] for r in train_rows])
    m = GradientBoostingClassifier(max_depth=2, n_estimators=60, learning_rate=0.05,
                                   min_samples_leaf=40, subsample=0.8, random_state=0)
    m.fit(Xtr, y, sample_weight=train_weights(train_rows))
    return m.predict_proba(Xte)[:, 1]


# ---------------------------------------------------------------- scoring

def scores(rows, pred):
    y = np.array([r['y'] for r in rows], dtype=float)
    b = (pred - y) ** 2
    out = {}
    out['overall'] = float(b.mean())
    for d in ('political', 'nonpolitical'):
        m = np.array([r['domain'] == d for r in rows])
        out[d] = float(b[m].mean()) if m.any() else None
    ev_w = np.array([1.0 / r['n_cp'] for r in rows])
    out['event_weighted'] = float((b * ev_w).sum() / ev_w.sum())
    fam_ev = collections.defaultdict(set)
    for r in rows:
        fam_ev[r['family']].add(r['event'])
    fw = np.array([1.0 / r['n_cp'] / len(fam_ev[r['family']]) for r in rows])
    out['family_weighted'] = float((b * fw).sum() / fw.sum())
    by_pos = {}
    for k in ('first', 'middle', 'last'):
        m = np.array([(r['position'] == 1) if k == 'first' else (r['position'] == r['of']) if k == 'last'
                      else (1 < r['position'] < r['of']) for r in rows])
        by_pos[k] = float(b[m].mean())
    out['by_position'] = by_pos
    out['n_checkpoints'] = len(rows)
    out['n_events'] = len({r['event'] for r in rows})
    out['n_families'] = len(fam_ev)
    return out


def family_bootstrap(rows, pred_a, pred_b, reps=4000, seed=0):
    """Event-weighted Brier difference a - b; resample families with replacement."""
    y = np.array([r['y'] for r in rows], dtype=float)
    diff = ((pred_a - y) ** 2 - (pred_b - y) ** 2) / np.array([r['n_cp'] for r in rows])
    fams = sorted({r['family'] for r in rows})
    idx = {f: i for i, f in enumerate(fams)}
    fam_sum = np.zeros(len(fams))
    fam_n = np.zeros(len(fams))
    for i, r in enumerate(rows):
        fam_sum[idx[r['family']]] += diff[i]
    for e in {(r['family'], r['event']) for r in rows}:
        fam_n[idx[e[0]]] += 1
    rng = np.random.default_rng(seed)
    draws = rng.integers(0, len(fams), size=(reps, len(fams)))
    stats = fam_sum[draws].sum(1) / fam_n[draws].sum(1)
    point = fam_sum.sum() / fam_n.sum()
    return dict(diff=float(point), ci95=[float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))],
                share_a_better=float((stats < 0).mean()))


def lofo(rows, fn):
    """Leave-one-family-out predictions."""
    pred = np.zeros(len(rows))
    fams = sorted({r['family'] for r in rows})
    for f in fams:
        tr = [r for r in rows if r['family'] != f]
        te_idx = [i for i, r in enumerate(rows) if r['family'] == f]
        pred[te_idx] = fn(tr, [rows[i] for i in te_idx])
    return pred


def ev_brier(rows, pred):
    return scores(rows, pred)['event_weighted']


# ---------------------------------------------------------------- main

def run(rows, label):
    dev = [r for r in rows if r['split'] in ('train', 'validation')]
    test = [r for r in rows if r['split'] == 'test']
    crowd_dev = np.array([r['p'] for r in dev])
    crowd_test = np.array([r['p'] for r in test])
    res = {'label': label, 'cv': {}, 'test': {}, 'chosen_lambda': {}, 'coefficients': {}, 'bootstrap': {}}
    res['cv']['crowd'] = scores(dev, crowd_dev)
    res['test']['crowd'] = scores(test, crowd_test)

    cv_preds = {'crowd': crowd_dev}
    test_preds = {'crowd': crowd_test}
    for model in MODELS + ['horizon_only_leak_check']:
        best = None
        for lam in LAMBDAS:
            pr = lofo(dev, lambda tr, te: predict(tr, te, model, lam)[0])
            s = ev_brier(dev, pr)
            if best is None or s < best[0]:
                best = (s, lam, pr)
        _, lam, pr = best
        cv_preds[model] = pr
        res['chosen_lambda'][model] = lam
        res['cv'][model] = scores(dev, pr)
        tp, coef = predict(dev, test, model, lam)
        test_preds[model] = tp
        res['test'][model] = scores(test, tp)
        res['coefficients'][model] = coef
    try:
        cv_preds['gbm_depth2'] = lofo(dev, predict_gbm)
        res['cv']['gbm_depth2'] = scores(dev, cv_preds['gbm_depth2'])
        test_preds['gbm_depth2'] = predict_gbm(dev, test)
        res['test']['gbm_depth2'] = scores(test, test_preds['gbm_depth2'])
    except ImportError:
        res['cv']['gbm_depth2'] = res['test']['gbm_depth2'] = 'scikit-learn not installed'

    for name in test_preds:
        if name == 'crowd':
            continue
        res['bootstrap'][name] = {
            'test_vs_crowd': family_bootstrap(test, test_preds[name], crowd_test),
            'test_vs_platt': family_bootstrap(test, test_preds[name], test_preds['platt']),
            'cv_vs_crowd': family_bootstrap(dev, cv_preds[name], crowd_dev),
        }
    # leak check: horizon alone, no crowd, vs the base rate
    base = lofo(dev, lambda tr, te: np.full(len(te), np.average([r['y'] for r in tr], weights=train_weights(tr))))
    res['cv']['base_rate_only'] = scores(dev, base)
    res['bootstrap']['horizon_only_leak_check']['cv_vs_base_rate'] = family_bootstrap(dev, cv_preds['horizon_only_leak_check'], base)
    preds_out = [dict(checkpoint_id=r['checkpoint_id'], split=r['split'], **{k: round(float(v[i]), 5) for k, v in test_preds.items()})
                 for i, r in enumerate(test)]
    return res, preds_out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=OUT_DIR)
    a = ap.parse_args()
    rows = load_rows()
    results = {}
    usable_res, usable_preds = run([r for r in rows if r['usable']], 'usable events (320 / 1,553 checkpoints)')
    all_res, _ = run(rows, 'all events (420 / 2,037 checkpoints)')
    results['usable'] = usable_res
    results['all'] = all_res
    with open(os.path.join(a.out, 'results.json'), 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=1)
    with open(os.path.join(a.out, 'test_predictions.jsonl'), 'w', encoding='utf-8') as f:
        for p in usable_preds:
            f.write(json.dumps(p) + '\n')
    for key, res in results.items():
        print('\n==', res['label'])
        for part in ('cv', 'test'):
            print(' ', part)
            for name, s in res[part].items():
                if isinstance(s, str):
                    print('   %-24s %s' % (name, s))
                    continue
                print('   %-24s ovr %.5f pol %s nonpol %s ev %.5f fam %.5f' % (
                    name, s['overall'], '%.5f' % s['political'] if s['political'] is not None else '  -   ',
                    '%.5f' % s['nonpolitical'] if s['nonpolitical'] is not None else '  -   ',
                    s['event_weighted'], s['family_weighted']))
        for name, b in res['bootstrap'].items():
            print('  ', name, json.dumps(b))


if __name__ == '__main__':
    main()
