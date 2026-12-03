"""Turn weekly official releases (FRED copies) into dated claims for slice questions.
Release times follow each publisher's fixed weekly schedule; only releases strictly
between snapshot and cutoff are kept. Values are FRED's current vintage."""
import csv, json, sys, datetime as dt
from zoneinfo import ZoneInfo
ET = ZoneInfo('America/New_York'); UTC = dt.timezone.utc
HOL_MON = {'2026-05-25', '2026-09-07', '2026-10-12'}  # EIA Monday releases slip to Tuesday
def load(k):
    return [(r['observation_date'], r[k]) for r in csv.DictReader(open(f'fred/{k}.csv'))]
def at(d, days, h, m):
    x = dt.date.fromisoformat(d) + dt.timedelta(days=days)
    return dt.datetime(x.year, x.month, x.day, h, m, tzinfo=ET).astimezone(UTC)
SER = {
 'ICSA': dict(rel=lambda d: at(d, 5, 8, 30), fmt=lambda d, v, p: f"U.S. Labor Department: seasonally adjusted initial jobless claims were {int(v):,} in the week ending {d}" + (f" (prior week {int(p):,})." if p else "."), name='DOL weekly claims (FRED ICSA)'),
 'CCSA': dict(rel=lambda d: at(d, 12, 8, 30), fmt=lambda d, v, p: f"U.S. Labor Department: seasonally adjusted continuing claims were {int(v):,} in the week ending {d}" + (f" (prior week {int(p):,})." if p else "."), name='DOL weekly claims (FRED CCSA)'),
 'GASREGW': dict(rel=lambda d: at(d, 1 if d in HOL_MON else 0, 17, 0), fmt=lambda d, v, p: f"EIA: the U.S. average retail price of regular gasoline was ${float(v):.3f}/gal on {d}" + (f" (prior week ${float(p):.3f})." if p else "."), name='EIA Gasoline and Diesel Fuel Update (FRED GASREGW)'),
 'GASDESW': dict(rel=lambda d: at(d, 1 if d in HOL_MON else 0, 17, 0), fmt=lambda d, v, p: f"EIA: the U.S. average on-highway diesel price was ${float(v):.3f}/gal on {d}" + (f" (prior week ${float(p):.3f})." if p else "."), name='EIA Gasoline and Diesel Fuel Update (FRED GASDESW)'),
 'MORTGAGE30US': dict(rel=lambda d: at(d, 0, 12, 0), fmt=lambda d, v, p: f"Freddie Mac PMMS: the average 30-year fixed mortgage rate was {float(v):.2f}% in the week of {d}" + (f" (prior week {float(p):.2f}%)." if p else "."), name='Freddie Mac PMMS (FRED MORTGAGE30US)'),
}
MAP = [('KXJOBLESSCLAIMS', 'ICSA'), ('KXCONTCLAIMS', 'CCSA'), ('KXDIESELW', 'GASDESW'), ('KXAAAGASW', 'GASREGW'),
       ('KX30YMORTW', 'MORTGAGE30US'), ('KXMBAAPPS', 'MORTGAGE30US'), ('KXHOUSINGSTART', 'MORTGAGE30US'),
       ('KXEHSALES', 'MORTGAGE30US'), ('KXNHSALES', 'MORTGAGE30US'), ('KXCPI-', 'GASREGW'),
       ('KXPAYROLLS', 'ICSA'), ('KXU3', 'ICSA'), ('KXJOLTSOPEN', 'ICSA'), ('KXUSRETAIL', 'GASREGW')]
def lvl(k): return dict(load(k))
def mon(m): return dt.date.fromisoformat(m+'-01')
def prev(m):
    d = mon(m) - dt.timedelta(days=1); return d.strftime('%Y-%m')
MN = lambda m: mon(m).strftime('%B %Y')
def pct(k, m):
    L = lvl(k); a, b = L.get(prev(m)+'-01'), L.get(m+'-01')
    return None if a is None or b is None else 100 * (float(b) / float(a) - 1)
def monthly_text(kind, m):
    if kind == 'CPI':
        h, c = pct('CPIAUCSL', m), pct('CPILFESL', m)
        return None if h is None else f"BLS: the seasonally adjusted CPI changed {h:+.1f}% in {MN(m)} (core CPI {c+0:+.1f}%)."
    if kind == 'PPI':
        h = pct('PPIFIS', m)
        return None if h is None else f"BLS: the PPI for final demand changed {h:+.1f}% in {MN(m)}."
    if kind == 'ES':
        P, U = lvl('PAYEMS'), lvl('UNRATE')
        a, b = P.get(prev(m)+'-01'), P.get(m+'-01')
        return None if a is None or b is None else f"BLS Employment Situation: nonfarm payrolls changed by {int(b)-int(a):+,}k in {MN(m)} and the unemployment rate was {U[m+'-01']}%."
    if kind == 'JOLTS':
        J = lvl('JTSJOL'); v = J.get(m+'-01')
        return None if v is None else f"BLS JOLTS: job openings were {int(v)/1000:.2f} million in {MN(m)}."
SCHED = [l.split() for l in open('fred/bls_schedule_2026.txt') if l.strip()]
MONTHLY = [('KXCPI', ['PPI']), ('KXPCE', ['CPI', 'PPI']), ('KXPAYROLLS', ['JOLTS']), ('KXU3', ['JOLTS']),
           ('KXJOLTSOPEN', ['ES']), ('KXUSPPIYOY', ['CPI']), ('KXUSRETAIL', ['CPI']), ('FED', ['CPI', 'ES', 'PPI'])]

def main():
    out = []
    SRC = sys.argv[1] if len(sys.argv) > 1 else 'slice.json'
    OUT = sys.argv[2] if len(sys.argv) > 2 else 'official_claims.jsonl'
    QS = json.load(open(SRC)) if SRC.endswith('.json') else [json.loads(l) for l in open(SRC)]
    for q in QS:
        k = q['event_key']
        ser = next((s for p, s in MAP if k.startswith('kalshi:' + p)), None)
        isfed = k.startswith('polymarket:') and ' Fed ' in ' ' + q['question'] + ' '
        kinds = next((ks for p, ks in MONTHLY if (p == 'FED' and isfed) or k.startswith('kalshi:' + p)), [])
        if not ser and not kinds: continue
        snap = dt.datetime.fromisoformat(q['snapshot_utc']); cut = dt.datetime.fromisoformat(q['forecast_as_of_utc'])
        rows = load(ser) if ser else []; claims = []
        for kind, m, d, t in SCHED:
            if kind not in kinds: continue
            h, mi = map(int, t.split(':')); r = at(d, 0, h, mi)
            txt = monthly_text(kind, m)
            if txt and snap < r < cut:
                sid = {'CPI': 'CPIAUCSL', 'PPI': 'PPIFIS', 'ES': 'PAYEMS', 'JOLTS': 'JTSJOL'}[kind]
                claims.append(dict(text=txt, url=f'https://fred.stlouisfed.org/series/{sid}', pub=r.strftime('%Y-%m-%dT%H:%M:%SZ'),
                                   source=f'BLS {kind} release (values: FRED {sid}, current vintage)', kind='official_release'))
        for i, (d, v) in enumerate(rows):
            r = SER[ser]['rel'](d)
            if snap < r < cut:
                p = rows[i - 1][1] if i and (dt.date.fromisoformat(d) - dt.date.fromisoformat(rows[i-1][0])).days == 7 else None
                claims.append(dict(text=SER[ser]['fmt'](d, v, p), url=f'https://fred.stlouisfed.org/series/{ser}',
                                   pub=r.strftime('%Y-%m-%dT%H:%M:%SZ'), source=SER[ser]['name'], kind='official_release'))
        assert all(snap < dt.datetime.fromisoformat(c['pub'].replace('Z', '+00:00')) < cut for c in claims)
        claims.sort(key=lambda c: c['pub'])
        out.append(dict(event_key=k, series=ser, monthly=kinds, claims=claims))
    with open(OUT, 'w') as f:
        for r in out: f.write(json.dumps(r) + '\n')
    for r in out: print(len(r['claims']), r['series'], r['monthly'], r['event_key'][:60])


if __name__ == '__main__':
    main()
