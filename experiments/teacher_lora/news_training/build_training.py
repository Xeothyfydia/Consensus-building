"""Build news_training.zip: teacher-labelled training packets with in-window claims.

Inputs (this folder): price_requests.jsonl, official_claims_all.jsonl, official_labels.jsonl,
news_notes.jsonl, news_labels.jsonl, crowd_prices.jsonl (from the handoff session).
Questions and resolution criteria come from updated_teacher_packets.zip (train and
validation splits only). Outcomes are never read: score files are opened only for the
family field, and no outcome value is copied.
"""
import hashlib, io, json, sys, zipfile, datetime as dt
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
from runtime import parse  # noqa: E402

ARCHIVE = ROOT / 'updated_dataset/updated_teacher_packets.zip'
HELD_OUT = [ROOT / 'fresh_batch_2026_12/fresh_batch_2026_12.zip', ROOT / 'fresh_batch_2/fresh_batch_2.zip']
POLY_SUFFIX = "\n\nThis question resolves Yes only if the outcome named in the question is the declared winner or event; otherwise No."


def jl(path):
    return [json.loads(l) for l in Path(path).read_text(encoding='utf-8').splitlines() if l.strip()]


def ts(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))


import os
prices_path = Path(os.environ.get('CROWD_PRICES', HERE / 'crowd_prices.jsonl'))
if not prices_path.exists():
    sys.exit('crowd_prices.jsonl is missing: ask the handoff session for crowd prices at each snapshot_utc first.')
prices = {r['event_key']: r for r in jl(prices_path)}
requests = {r['event_key']: r for r in jl(HERE / 'price_requests.jsonl')}

base, family = {}, {}
with zipfile.ZipFile(ARCHIVE) as z:
    for split in ('train', 'validation'):
        for l in z.read(f'{split}_packets.jsonl').decode().splitlines():
            p = json.loads(l); base[p['event_key']] = dict(p, split=split)
        for l in z.read(f'{split}_scores.jsonl').decode().splitlines():
            r = json.loads(l); family[r['event_key']] = r['family']  # family only

held_keys, held_fams = set(), set()
for zp in HELD_OUT:
    with zipfile.ZipFile(zp) as z:
        held_keys |= {json.loads(l)['event_key'] for l in z.read('packets.jsonl').decode().splitlines()}
        held_fams |= {json.loads(l)['family'] for l in z.read('scores.jsonl').decode().splitlines()}

official = {r['event_key']: r['claims'] for r in jl(HERE / 'official_claims_all.jsonl')}
news = {r['event_key']: r['claims'] for r in jl(HERE / 'news_notes.jsonl')}
# Claim ids in each answer follow the claim order of the file its label was written from.
labels = [dict(l, _claims=official[l['event_key']], _src='label_rule.py') for l in jl(HERE / 'official_labels.jsonl')]
labels += [dict(l, _claims=news[l['event_key']], _src='news_labels.py') for l in jl(HERE / 'news_labels.jsonl')]
assert len({l['event_key'] for l in labels}) == len(labels), 'duplicate label'

rows, excluded = {'train': [], 'validation': []}, []
for lab in labels:
    k = lab['event_key']; q = requests[k]; b = base[k]
    assert k not in held_keys and family[k] not in held_fams, f'held-out overlap: {k}'
    price = prices.get(k, {}).get('crowd_probability')
    if price is None or not 0.03 <= price <= 0.97:
        excluded.append({'event_key': k, 'reason': 'no crowd price' if price is None else 'crowd outside 3-97% band'}); continue
    snap, cut = ts(q['snapshot_utc']), ts(q['forecast_as_of_utc'])
    url_ids, sources, evidence = {}, [], []
    for c in lab['_claims']:
        avail = ts(c['pub'])
        assert snap < avail < cut, (k, c['url'], avail)
        sk = (c['url'], c['pub'])
        if sk not in url_ids:
            url_ids[sk] = f"src-{len(url_ids) + 1:02d}"
            official = c.get('kind') == 'official_release'
            src = {'source_id': url_ids[sk], 'available_utc': avail.isoformat(), 'url': c['url'],
                   'available_basis': 'publisher release calendar' if official else 'visible date or page metadata; noon UTC when only a date is shown'}
            if 'excerpt' in c:
                src['excerpt_sha256'] = hashlib.sha256(c['excerpt'].encode()).hexdigest()
            sources.append(src)
        evidence.append({'text': c['text'], 'source_ids': [url_ids[sk]]})
    rule = b['resolution_criteria']
    packet = {'question': b['question'], 'resolution_criteria': rule, 'crowd_probability': price,
              'crowd_observed_at_utc': snap.isoformat(), 'forecast_as_of_utc': cut.isoformat(),
              'evidence': evidence, 'sources': sources, 'event_key': k}
    parse(json.dumps(lab['answer']), packet, legacy=True)
    assert len(evidence) >= 2
    rows[b['split']].append({'event_key': k, 'family': family[k], 'packet': packet, 'answer': lab['answer'],
                             'label_source': lab['_src']})


def dump(rs):
    return ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in sorted(rs, key=lambda r: r['event_key'])).encode()


files = {f'{s}_labels.jsonl': dump(rows[s]) for s in rows}
mix = {s: {j: sum(r['answer']['judgment'] == j for r in rows[s]) for j in ('crowd_too_low', 'crowd_too_high', 'no_change')} for s in rows}
manifest = {
    'built_by': 'experiments/teacher_lora/news_training/build_training.py',
    'rule': 'crowd snapshot = cutoff - 21 days; every claim published strictly between snapshot and cutoff; packets need 2+ claims',
    'counts': {s: len(rows[s]) for s in rows}, 'families': {s: len({r['family'] for r in rows[s]}) for s in rows},
    'label_mix': mix, 'excluded': excluded,
    'held_out_checked': [str(p.relative_to(ROOT)) for p in HELD_OUT],
    'file_sha256': {n: hashlib.sha256(d).hexdigest() for n, d in files.items()},
}
files['manifest.json'] = json.dumps(manifest, indent=1, ensure_ascii=False).encode()
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
    for name, data in files.items():
        info = zipfile.ZipInfo(name, date_time=(2026, 12, 3, 0, 0, 0)); info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, data)
Path(os.environ.get('OUT_ZIP', HERE / 'news_training.zip')).write_bytes(buf.getvalue())
print(json.dumps({k: manifest[k] for k in ('counts', 'families', 'label_mix')}), 'excluded', len(excluded))
