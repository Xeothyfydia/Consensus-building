"""Fixed, outcome-blind labelling rule for questions whose claims are official releases.

Written before any label was produced. It reads only the claims released strictly
inside each question's window (snapshot < release < cutoff) plus the last value
released at or before the snapshot. It never reads outcomes or post-cutoff rows.

Each in-window claim gets a vote in {-1, 0, +1} for the YES side of the question:
  weekly level series (claims, gas, diesel, mortgage rate): sign of the move from
    the value known at the snapshot to the newest in-window value, if larger than EPS;
  linked series (mortgage rate for housing and MBA questions, gas for CPI and retail,
    claims for payroll and unemployment questions): the same move, signed by the link;
  monthly BLS releases: hot/cool or strong/weak bands below.
Net vote > 0 -> +0.1 log-odds, < 0 -> -0.1, else 0. "No change" Fed questions -> 0.
"""
import csv, json, re, sys, datetime as dt
from pathlib import Path

HERE = Path(__file__).parent
EPS = {'ICSA': 5000, 'CCSA': 15000, 'GASREGW': 0.05, 'GASDESW': 0.05, 'MORTGAGE30US': 0.10}
# prefix -> (weekly series, sign of link to YES, monthly kind -> sign of link to YES)
INFL = {'CPI': 1, 'PPI': 1}
RULES = [
    ('KXJOBLESSCLAIMS', 'ICSA', 1, {}), ('KXCONTCLAIMS', 'CCSA', 1, {}),
    ('KXDIESELW', 'GASDESW', 1, {}), ('KXAAAGASW', 'GASREGW', 1, {}),
    ('KX30YMORTW', 'MORTGAGE30US', 1, {}), ('KXMBAAPPS', 'MORTGAGE30US', -1, {}),
    ('KXHOUSINGSTART', 'MORTGAGE30US', -1, {}), ('KXEHSALES', 'MORTGAGE30US', -1, {}),
    ('KXNHSALES', 'MORTGAGE30US', -1, {}),
    ('KXCPICORE', None, 0, INFL), ('KXCPI', 'GASREGW', 1, INFL), ('KXPCE', None, 0, INFL),
    ('KXUSPPIYOY', None, 0, INFL), ('KXUSRETAIL', 'GASREGW', 1, {'CPI': 1}),
    ('KXPAYROLLS', 'ICSA', -1, {'JOLTS': 1, 'ES': 1}), ('KXU3', 'ICSA', 1, {'JOLTS': -1, 'ES': -1}),
    ('KXJOLTSOPEN', 'ICSA', -1, {'ES': 1}),
]
FED_KINDS = {'CPI': 1, 'PPI': 1, 'ES': 1, 'JOLTS': 1}  # +1 = hawkish


def series(k):
    return [(r['observation_date'], float(r[k])) for r in csv.DictReader(open(HERE / f'fred/{k}.csv'))]


def monthly_vote(text, q=None):
    """+1 hot/strong, -1 cool/weak, 0 neutral, from the claim text (and, for monthly
    inflation questions, the question's own threshold)."""
    if m := re.search(r'CPI changed ([+-][\d.]+)% .*core CPI ([+-][\d.]+)%', text):
        h, c = float(m[1]), float(m[2])
        if q is not None:
            key = q['event_key']
            t = re.search(r'-T(-?[\d.]+)$', key)
            core = 'CORE' in key
            if t and ('KXCPI' in key or 'KXPCE' in key):
                v, T = (c if core else h), float(t[1])
                return 1 if v > T else -1 if v < T else 0
            if core:
                return 1 if c >= 0.3 else -1 if c <= 0.1 else 0
        return 1 if h >= 0.4 or c >= 0.3 else -1 if h <= 0.1 and c <= 0.2 else 0
    if m := re.search(r'final demand changed ([+-][\d.]+)%', text):
        if q is not None and 'CORE' in q['event_key']:
            return 0  # headline PPI says little about core inflation
        v = float(m[1]); return 1 if v >= 0.4 else -1 if v <= 0.0 else 0
    if m := re.search(r'payrolls changed by ([+-][\d,]+)k', text):
        v = int(m[1].replace(',', '')); return 1 if v >= 150 else -1 if v <= 50 else 0
    return 0


def kind_of(claim):
    m = re.match(r'BLS (\w+) release', claim['source'])
    return m[1] if m else None


def label(q, claims):
    k = q['event_key']
    pub = [dt.datetime.fromisoformat(c['pub'].replace('Z', '+00:00')) for c in claims]
    votes = [0] * len(claims)
    fed = k.startswith('polymarket:')
    if fed:
        t = q['question'].lower()
        if 'no change' in t:
            return 0, votes, 'Fed "no change" questions are held: hot and cool data both move probability between hike and cut.'
        side = 1 if ('increase' in t or 'hike' in t) else -1 if 'decrease' in t else 0
        for i, c in enumerate(claims):
            votes[i] = side * FED_KINDS.get(kind_of(c), 0) * monthly_vote(c['text'])
    else:
        pre, ser, wsign, mon = next(r for r in RULES if k.startswith('kalshi:' + r[0]))
        for i, c in enumerate(claims):
            kd = kind_of(c)
            if kd:
                if kd == 'JOLTS':
                    continue  # level alone has no direction; handled below
                votes[i] = mon.get(kd, 0) * monthly_vote(c['text'], q)
        if 'JOLTS' in mon:
            for i, c in enumerate(claims):
                if kind_of(c) == 'JOLTS':
                    m = re.search(r'were ([\d.]+) million in (\w+ \d{4})', c['text'])
                    month = dt.datetime.strptime(m[2], '%B %Y').date()
                    J = dict(series('JTSJOL'))
                    prev = (month.replace(day=1) - dt.timedelta(days=1)).replace(day=1).isoformat()
                    d = J[month.isoformat()] - J[prev]  # previous month was already public
                    votes[i] = mon['JOLTS'] * (1 if d >= 300 else -1 if d <= -300 else 0)
        if ser:
            idx = [i for i, c in enumerate(claims) if c['url'].endswith('/' + ser)]
            if idx:
                snap = dt.datetime.fromisoformat(q['snapshot_utc'])
                import official_claims as oc  # noqa: E402
                rows = series(ser)
                known = [v for d, v in rows if oc.SER[ser]['rel'](d) <= snap]
                newest = float(re.search(r'(?:were|was) \$?([\d,.]+)', claims[idx[-1]]['text'])[1].replace(',', ''))
                if known:
                    d = newest - known[-1]
                    v = wsign * (1 if d >= EPS[ser] else -1 if d <= -EPS[ser] else 0)
                    votes[idx[-1]] = v
    net = sum(votes)
    shift = 0.1 if net > 0 else -0.1 if net < 0 else 0
    return shift, votes, None


def answer(q, claims):
    shift, votes, why = label(q, claims)
    ids = list(range(1, len(claims) + 1))
    sign = 1 if shift > 0 else -1 if shift < 0 else 0
    support = [i for i, v in zip(ids, votes) if sign and v == sign] or ids[-2:]
    counter = [i for i, v in zip(ids, votes) if sign and v == -sign][:1]
    if why is None:
        if sign:
            why = (f"Releases published after the crowd snapshot point {'toward' if sign > 0 else 'away from'} YES "
                   f"(claims {', '.join(map(str, support[:2]))}); the crowd could not have priced them, so a small shift is justified.")
        else:
            why = 'Releases since the crowd snapshot are mixed or small relative to normal weekly or monthly noise, so the crowd forecast stands.'
    return dict(judgment='crowd_too_low' if sign > 0 else 'crowd_too_high' if sign < 0 else 'no_change',
                evidence=support[:2], counterpoint=counter, rationale=why, log_odds_shift=shift)


if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
    src = sys.argv[1] if len(sys.argv) > 1 else HERE / 'price_requests.jsonl'
    claims_file = sys.argv[2] if len(sys.argv) > 2 else HERE / 'official_claims_all.jsonl'
    qs = {r['event_key']: r for r in map(json.loads, open(src))}
    out = []
    for r in map(json.loads, open(claims_file)):
        if len(r['claims']) < 2:
            continue
        a = answer(qs[r['event_key']], r['claims'])
        out.append(dict(event_key=r['event_key'], answer=a))
    with open(HERE / 'official_labels.jsonl', 'w') as f:
        for o in out:
            f.write(json.dumps(o) + '\n')
    from collections import Counter
    print(len(out), Counter(o['answer']['judgment'] for o in out))
