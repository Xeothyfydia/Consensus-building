"""Build the fresh-family batch ZIP. Run from repo root: python3 -I build_batch.py CANDIDATES_JSON"""
import json, sys, zipfile, hashlib, io, datetime as dt
from pathlib import Path
D = Path('experiments/teacher_lora/fresh_batch_2026_12')
cands = {c['event_key']: c for c in json.load(open(sys.argv[1]))['candidates']}
prices = {r['event_key']: r for r in map(json.loads, open(D/'crowd_prices.jsonl'))}
drafts = {r['event_key']: r for r in map(json.loads, open(D/'drafts/draft_packets.jsonl'))}
nowin = json.load(open(D/'drafts/no_window_evidence.json'))
# Publication time where the page shows no machine-readable timestamp (documented basis).
INFERRED = {
 'gosugamers-79476': ('2026-11-06T23:59:00+00:00', 'page shows relative date only; match on 6 Nov per text, assumed published same day'),
 'gosugamers-79483': ('2026-11-09T23:59:00+00:00', 'page shows relative date only; match on 9 Nov per text, assumed published same day'),
 'olbg-kane-new-contract': ('2026-10-12T09:58:00+00:00', "visible 'Updated: Oct 12, 09:58', no year; 2026 from title"),
 'olbg-kane-leads-mbappe': ('2026-10-12T10:01:00+00:00', "visible 'Updated: Oct 12, 10:01', no year; 2026 from title"),
 'globalnews-12110250': ('2026-10-22T17:51:00+00:00', "visible 'Updated October 22, 2026 12:51 pm' read as Central time"),
}
DROP = {
 'kalshi:KXTRUMPHUANGBACK-27JAN01-27JAN01': 'market opened 15 Nov, after the planned snapshot; also an unresolved leakage risk',
 'polymarket:0x55cdf4418f38ae5a9a908fa8f944f5ac2ac257fd199f1edf8fed94591cf18e91': 'market opened 6 Nov, after the planned snapshot',
 'kalshi:KXDATACENTERMEASURES-26NOV03-JVL': 'market opened 24 Oct, after the planned snapshot',
}
def ts(s): return dt.datetime.fromisoformat(s)
packets, scores, excluded, gaps = [], [], [], {}
for key, c in cands.items():
    if c['status'] != 'candidate_pending_review': continue
    if key in DROP: excluded.append({'event_key': key, 'reason': DROP[key]}); continue
    p = prices[key]; crowd = p['crowd_probability']
    if crowd is None or not 0.03 <= crowd <= 0.97:
        excluded.append({'event_key': key, 'reason': 'no price or outside 3-97% band at new snapshot'}); continue
    cutoff = ts(c['forecast_as_of_utc']); snap = ts(p['crowd_observed_at_utc'])
    planned = cutoff - dt.timedelta(days=21)
    gaps[key] = round((planned - snap).total_seconds() / 3600, 1)
    rule = p['rules_text'].strip()
    if key.startswith('polymarket:'):
        rule += f"\n\nThis question resolves Yes only if the outcome named in the question is the declared winner; otherwise No."
    d = drafts.get(key)
    question = d['question'] if d else c['market_question']
    evidence, sources = (d['evidence'], d['sources']) if d else ([], [])
    out_sources = []
    for s in sources:
        avail, basis = (s['published_utc'], 'page metadata or visible timestamp') if s.get('published_utc') else INFERRED[s['source_id']]
        avail = ts(avail.replace('Z', '+00:00'))
        assert snap < avail < cutoff, (key, s['source_id'], avail)
        out_sources.append({'source_id': s['source_id'], 'available_utc': avail.isoformat(), 'url': s['url'],
                            'available_basis': basis, 'excerpt_sha256': s['excerpt_sha256']})
    if not d: assert key in nowin, key
    packets.append({'question': question, 'resolution_criteria': rule, 'crowd_probability': crowd,
                    'crowd_observed_at_utc': snap.isoformat(), 'forecast_as_of_utc': cutoff.isoformat(),
                    'evidence': evidence, 'sources': out_sources, 'event_key': key})
    assert type(c['outcome']) is int and c['outcome'] in (0, 1)
    scores.append({'event_key': key, 'family': c['family'], 'outcome': c['outcome'], 'crowd_probability': crowd})
# Overlap check, mirroring the notebook (plus original archive and both holdouts).
prior = []
for z, names in (('experiments/teacher_lora/teacher-packets.zip', None), ('experiments/teacher_lora/updated_dataset/updated_teacher_packets.zip', None),
                 ('experiments/teacher_lora/next_fresh_family_holdout/next_fresh_family_holdout.zip', None),
                 ('experiments/teacher_lora/expanded_fresh_family_holdout/expanded_fresh_family_holdout.zip', None)):
    with zipfile.ZipFile(z) as a:
        for n in a.namelist():
            if n.endswith('scores.jsonl'):
                prior += [json.loads(l) for l in a.read(n).splitlines() if l.strip()]
aliases = {"berlin-state-election-2026": "german-elections-2026", "israel-legislative-election-2026": "israel-elections-2026"}
used = {aliases.get(r['family'], r['family']) for r in prior}
assert not ({p['event_key'] for p in packets} & {r['event_key'] for r in prior}), 'event overlap'
assert not ({aliases.get(s['family'], s['family']) for s in scores} & used), 'family overlap'
assert len({s['family'] for s in scores}) == len(scores)
def jl(rows): return ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows).encode()
pb, sb = jl(packets), jl(scores)
multi = sum(len(p['evidence']) >= 2 for p in packets)
manifest = {
 'batch': 'fresh_batch_2026_12', 'purpose': 'Frozen claim-count coverage test on unused families (DIAGNOSTIC = frozen_coverage_test).',
 'candidate_screen': 'training_data/simple_forecasting_v1/verification/fresh_batch_candidates_2026-12-02_DO_NOT_PROMPT.json @ 2967425',
 'timing_rule': 'Forecast cutoff unchanged from the screen. Crowd snapshot planned at cutoff minus 21 days (last price at or before it). Evidence limited to sources available after the snapshot and before the cutoff.',
 'crowd_method': 'Kalshi: hourly yes bid/ask midpoint, last candle with both sides at or before the planned time. Polymarket: last CLOB price-history point (fidelity 60) at or before it.',
 'snapshot_gap_hours_vs_planned': {k: v for k, v in gaps.items() if v >= 1},
 'questions': len(packets), 'families': len(scores), 'multi_claim_packets': multi,
 'claim_count_distribution': {str(n): sum(len(p['evidence']) == n for p in packets) for n in sorted({len(p['evidence']) for p in packets})},
 'excluded': excluded,
 'checked_against': ['experiments/teacher_lora/teacher-packets.zip', 'experiments/teacher_lora/updated_dataset/updated_teacher_packets.zip',
                     'experiments/teacher_lora/next_fresh_family_holdout/next_fresh_family_holdout.zip', 'experiments/teacher_lora/expanded_fresh_family_holdout/expanded_fresh_family_holdout.zip'],
 'checked_family_aliases': aliases,
 'limitations': ['Sources are not byte-hashed page captures; excerpt_sha256 hashes the quoted excerpt only.',
                 'Some available_utc values are inferred (see available_basis).',
                 'Claims were curated by searching after resolution; claim text uses only in-window facts, but selection was not fully outcome-blind.',
                 'Ballon d\'Or claims are bookmaker odds (a second crowd), not news.',
                 'Single reviewer; no second check of claims.'],
 'file_sha256': {'packets.jsonl': hashlib.sha256(pb).hexdigest(), 'scores.jsonl': hashlib.sha256(sb).hexdigest()},
}
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
    for name, data in (('packets.jsonl', pb), ('scores.jsonl', sb), ('manifest.json', json.dumps(manifest, indent=1, ensure_ascii=False).encode())):
        info = zipfile.ZipInfo(name, date_time=(2026, 12, 2, 0, 0, 0)); info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, data)
out = D/'fresh_batch_2026_12.zip'; out.write_bytes(buf.getvalue())
print('questions', len(packets), 'multi', multi, 'dist', manifest['claim_count_distribution'], 'excluded', len(excluded))
print('gaps>=1h', manifest['snapshot_gap_hours_vs_planned'])
print('sha256', hashlib.sha256(buf.getvalue()).hexdigest())
