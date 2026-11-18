"""Post-generation blend diagnostic; never a model-generation input."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
V2 = ROOT / 'training_data/v2'


def fit_weight(rows):
    """Exact event-mean Brier minimizer on the convex interval [0, 1]."""
    if not rows:
        raise ValueError('No development observations; cannot choose a weight')
    numerator = sum((r['probabilities']['initial_ai'] - r['probabilities']['dated_crowd_proxy']) *
                    (r['provider_outcome'] - r['probabilities']['dated_crowd_proxy']) for r in rows)
    denominator = sum((r['probabilities']['initial_ai'] - r['probabilities']['dated_crowd_proxy']) ** 2 for r in rows)
    unconstrained = numerator / denominator if denominator else None
    return {'weight': min(1., max(0., unconstrained)) if denominator else 0.,
            'unconstrained_weight': unconstrained,
            'all_inputs_identical': denominator == 0}


def summarize(rows, weight):
    if not rows:
        return {'events': 0, 'brier': None}
    a = sum((r['probabilities']['initial_ai'] - r['probabilities']['dated_crowd_proxy']) ** 2 for r in rows) / len(rows)
    b = 2 * sum((r['probabilities']['initial_ai'] - r['probabilities']['dated_crowd_proxy']) *
                (r['probabilities']['dated_crowd_proxy'] - r['provider_outcome']) for r in rows) / len(rows)
    c = sum((r['probabilities']['dated_crowd_proxy'] - r['provider_outcome']) ** 2 for r in rows) / len(rows)
    return {'events': len(rows), 'families': len({r['event_family'] for r in rows}),
            'brier_polynomial_c_plus_b_w_plus_a_w_squared': {'c': c, 'b': b, 'a': a},
            'crowd_brier': c, 'blend_brier': c + b * weight + a * weight ** 2,
            'ai_brier': c + b + a,
            'any_positive_convex_weight_beats_crowd_on_this_sample': b < 0}


def main():
    path = V2 / 'seed_diagnostic_scores.json'
    body = path.read_bytes()
    rows = json.loads(body)['rows']
    # Preserve the existing partition. Never refit on train or evaluation outcomes.
    dev = [r for r in rows if r['partition'] == 'development_exposed']
    other = [r for r in rows if r['partition'] != 'development_exposed']
    fit = fit_weight(dev)
    report = {
        'formula': 'w * independent_initial_AI + (1-w) * dated_crowd_proxy',
        'selection': 'Exact event-mean Brier minimization on existing development_exposed partition only; w constrained to [0,1].',
        'input_sha256': hashlib.sha256(body).hexdigest(),
        'development_event_ids': [r['event_key'] for r in dev],
        'fit': fit,
        'development': summarize(dev, fit['weight']),
        'remaining_seed_fixed_weight': summarize(other, fit['weight']),
        'all_seed_fixed_weight_descriptive_only': summarize(rows, fit['weight']),
        'untouched_test_events_with_predictions': 0,
        'limitations': ['Only one development event; already exposed in prior research.',
                        'Remaining events are train candidates, not a held-out evaluation.',
                        'Source-selected sample and provider labels await independent review.',
                        'No gain rules out beneficial convex linear pooling only on this sample, not all complementary information or other methods.'],
        'model_calls': 0,
    }
    (V2 / 'weighted_blend_results.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
