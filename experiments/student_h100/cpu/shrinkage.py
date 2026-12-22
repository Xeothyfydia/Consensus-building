"""E31B. Run from the Git checkout with the E33 archive available."""
import csv
import numpy as np
from transfer import inputs, HERE


def evaluate(family, y, c, b, s, equal):
    names, index, n = np.unique(family, return_inverse=True, return_counts=True)
    k = len(names)
    def total(x):
        return np.bincount(index, weights=x) / (n if equal else 1)
    mass = total(np.ones(len(y)))
    counts = np.random.default_rng(42).multinomial(k, np.full(k, 1/k), size=10000)
    counts = np.vstack([np.ones(k), counts])
    weights = counts / (counts @ mass)[:, None]

    def outside(x):
        # Remove every occurrence of the held-out family, including bootstrap copies.
        return (counts @ x)[:, None] - counts*x

    d = b-c
    cross, square = total(d*(y-c)), total(d*d)
    crowd, base, student = [total((p-y)**2) for p in (c, b, s)]
    print('family' if equal else 'checkpoint', len(y), k,
          'crowd/base/student', *(f'{weights[0]@v:.6f}' for v in (crowd, base, student)))
    for name, num, den in [('brier', cross, square),
                           ('size', total(abs(s-c)), total(abs(d)))]:
        denominator = outside(den)
        w = np.clip(np.divide(outside(num), denominator, out=np.zeros_like(denominator),
                              where=denominator > 1e-14), 0, 1)
        pred = c + w[0, index]*d
        loss = crowd - 2*w*cross + w*w*square
        np.testing.assert_allclose(loss[0], total((pred-y)**2), atol=1e-12)
        for j in range(k):
            train = index != j
            a = np.ones(len(y)) if not equal else 1/n[index]
            a = a*train
            x, z = (d*(y-c), d*d) if name == 'brier' else (abs(s-c), abs(d))
            direct = np.clip((a@x)/(a@z), 0, 1) if a@z else 0
            np.testing.assert_allclose(w[0, j], direct, atol=1e-12)
        print(name, 'weight min/median/max', *(f'{v:.5f}' for v in np.quantile(w[0], [0,.5,1])),
              'Brier', f'{weights[0]@loss[0]:.6f}')
        for label, delta in [('control vs crowd', crowd-loss), ('student vs control', loss-student)]:
            score = (weights*delta).sum(axis=1)
            print(label, *(f'{v:+.6f}' for v in (score[0], *np.quantile(score[1:], [.025,.975]))))


if __name__ == '__main__':
    rows, y, p, parsed = inputs()
    f = np.array([r['family'] for r in rows])
    assert (len(rows), len(set(f)), parsed.sum()) == (499, 33, 498)
    with (HERE.parent/'job784/results.csv').open() as src:
        for r in csv.DictReader(src):
            if r['domain'] != 'all':
                continue
            for model in ['crowd', 'base', 'student']:
                loss = (p[model]-y)**2
                score = loss.mean() if r['weight']=='checkpoint' else np.mean(
                    [loss[f==key].mean() for key in sorted(set(f))])
                assert abs(score-float(r[model])) < 5.01e-7
    for label, mask in [('all', np.ones(len(y), bool)), ('parsed', parsed),
                        ('without Brazil elections', f!='brazil-elections-2026')]:
        print(label)
        for equal in [False, True]:
            evaluate(f[mask], y[mask], p['crowd'][mask], p['base'][mask], p['student'][mask], equal)
