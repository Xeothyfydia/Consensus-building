"""Prepare paired validation prompts without opening labels. Score frozen answers separately."""
import hashlib
import json
from pathlib import Path
import numpy as np
import e40
from e19b.precision import exact, QUOTE

HERE = Path(__file__).resolve().parent
ARMS = ('hidden', 'visible')


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def prepare():
    rows, variants, flags, _ = e40.prepare()
    pairs = {}
    corrected = 0
    for i, row in enumerate(rows):
        quote = QUOTE.findall(exact(row)['messages'][1]['content'])[0][1]
        hidden = '\n\n'.join(m['content'] for m in variants['hidden'][i]['messages'])
        field = e40.FIELD + 'unavailable'
        assert hidden.count(field) == 1
        visible = hidden.replace(field, e40.FIELD + quote)
        assert visible.replace(e40.FIELD + quote, field) == hidden
        corrected += int(quote != f"{row['crowd_probability']:.3f}")
        assert float(quote) == row['crowd_probability']
        pairs[row['checkpoint_id']] = dict(hidden=hidden, visible=visible)
    assert corrected == 111
    print('Full precision pairs:', len(pairs), 'corrected:', corrected,
          'SHA256:', sha(json.dumps(pairs, sort_keys=True)))
    return rows, pairs, flags


def score(path):
    rows, pairs, flags = prepare()
    records = list(map(json.loads, Path(path).read_text().splitlines()))
    by = {(a['id'], a['arm']): a for a in records}
    assert len(records) == len(by) == 998
    assert len({a['model'] for a in records}) == 1
    for key, prompts in pairs.items():
        for arm in ARMS:
            a = by[key, arm]
            assert a['prompt_sha256'] == sha(prompts[arm])
            p = a['probability']
            assert type(p) in (int, float) and 0 <= p <= 1 and a['rationale'].strip()
    labels = json.loads((HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
    for group in ['overall', 'political', 'nonpolitical', 'exclude_indirect']:
        families = {}
        for r, flag in zip(rows, flags):
            if group == 'exclude_indirect':
                if flag:
                    continue
            elif group not in ('overall', r['domain']):
                continue
            y = labels[r['event_key']]
            ps = [by[r['checkpoint_id'], arm]['probability'] for arm in ARMS]
            ps.append(r['crowd_probability'])
            families.setdefault(r['family'], []).append([(p-y)**2 for p in ps])
        n = np.array([len(g) for g in families.values()])
        s = np.array([np.sum(g, axis=0) for g in families.values()])
        idx = np.random.default_rng(42).integers(len(n), size=(10000, len(n)))
        for mode, x, w in [('checkpoint', s, n), ('family', s/n[:, None], np.ones_like(n))]:
            b = x.sum(axis=0)/w.sum()
            boot = x[idx].sum(axis=1)/w[idx].sum(axis=1)[:, None]
            print(group, mode, n.sum(), len(n), 'hidden visible crowd', b)
            for j in (0, 2):
                print('visible gain vs', ('hidden', '', 'crowd')[j], b[j]-b[1],
                      np.quantile(boot[:, j]-boot[:, 1], [.025, .975]))


if __name__ == '__main__':
    import sys
    if len(sys.argv) == 1:
        prepare()
    else:
        score(sys.argv[1])
