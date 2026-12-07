"""Scheduled deadline per event, read from the question and resolution text.

The decisive bound (forecast_stop_exclusive_utc) is when the deciding event
happened. For "by <date>" questions that resolved Yes early, it is earlier than
the question's own deadline, so "days to the bound" leaks the outcome. This
module takes as the scheduled deadline the latest of: the bound, the latest
explicit date in the question, and Polymarket's scheduled endDate
(platform_dates.json, fetched Dec 3 2026). Dates in the resolution criteria
are not used: they are mostly fallback clauses ("if not held by ...").
Kalshi close_time moves to the early-close date, so it is not used.
Writes deadlines.json next to this file.
"""
import datetime as dt
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INPUTS = os.path.join(ROOT, 'training_data/simple_forecasting_v1/verification/event_inputs.jsonl')
REVIEWS = os.path.join(ROOT, 'training_data/simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json')
CHECKPOINTS = os.path.join(ROOT, 'training_data/multi_checkpoint_v1/full/checkpoints.jsonl')

MONTHS = {m: i + 1 for i, m in enumerate(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'])}
MON = r'(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\.?'
P_MDY = re.compile(r'\b' + MON + r'\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(20\d\d)\b', re.I)
P_DMY = re.compile(r'\b(\d{1,2})\s+' + MON + r',?\s+(20\d\d)\b', re.I)
P_MY = re.compile(r'\b' + MON + r',?\s+(20\d\d)\b', re.I)
P_ISO = re.compile(r'\b(20\d\d)-(\d\d)-(\d\d)\b')


def month_end(y, m):
    return dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)


def dates_in(text):
    out = []
    for m in P_MDY.finditer(text):
        try:
            out.append(dt.date(int(m.group(3)), MONTHS[m.group(1)[:3].lower()], int(m.group(2))))
        except ValueError:
            pass
    for m in P_DMY.finditer(text):
        try:
            out.append(dt.date(int(m.group(3)), MONTHS[m.group(2)[:3].lower()], int(m.group(1))))
        except ValueError:
            pass
    stripped = P_DMY.sub(' ', P_MDY.sub(' ', text))
    for m in P_MY.finditer(stripped):
        out.append(month_end(int(m.group(2)), MONTHS[m.group(1)[:3].lower()]))
    for m in P_ISO.finditer(text):
        try:
            out.append(dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))))
        except ValueError:
            pass
    return [d for d in out if 2026 <= d.year <= 2027]


def build():
    inputs = {}
    for line in open(INPUTS, encoding='utf-8'):
        r = json.loads(line)
        inputs[r['event_key']] = r
    reviews = {r['event_key']: r for r in json.load(open(REVIEWS, encoding='utf-8'))}
    platform = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'platform_dates.json'), encoding='utf-8'))
    events = sorted({json.loads(l)['event_key'] for l in open(CHECKPOINTS, encoding='utf-8')})
    out = {}
    for e in events:
        bound = dt.datetime.fromisoformat(reviews[e]['forecast_stop_exclusive_utc'].replace('Z', '+00:00')).date()
        cands = [('bound', bound)]
        q = dates_in(inputs[e]['question'])
        if q:
            cands.append(('question', max(q)))
        end = platform.get(e, {}).get('endDate')
        if e.startswith('polymarket:') and end:
            cands.append(('polymarket_endDate', dt.date.fromisoformat(end[:10])))
        source, deadline = max(cands, key=lambda x: (x[1], x[0] != 'bound'))
        out[e] = dict(deadline=deadline.isoformat(), bound=bound.isoformat(), source=source,
                      gap_days=(deadline - bound).days)
    return out


if __name__ == '__main__':
    d = build()
    json.dump(d, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'deadlines.json'), 'w'), indent=1)
    import collections
    print(collections.Counter(v['source'] for v in d.values()))
    print('gap > 14 days:', sum(v['gap_days'] > 14 for v in d.values()))
