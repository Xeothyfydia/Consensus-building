"""Build fresh batch 2. Run from repo root: python3 -I experiments/teacher_lora/fresh_batch_2/build_batch.py

Inputs: candidates.jsonl (screen), curation/claim_notes.jsonl (claims, indexed by candidate row),
outcomes_DO_NOT_PROMPT.jsonl (read only here, never printed).
"""
import json, zipfile, hashlib, io, datetime as dt
from pathlib import Path
from urllib.parse import urlparse
D = Path('experiments/teacher_lora/fresh_batch_2')
rows = [json.loads(l) for l in open(D/'candidates.jsonl')]
notes = {}
for l in open(D/'curation/claim_notes.jsonl'):
    r = json.loads(l); notes[r['i']] = r
assert sorted(notes) == list(range(len(rows))), 'every candidate needs a curation row'
outcomes = {r['event_key']: r for r in map(json.loads, open(D/'outcomes_DO_NOT_PROMPT.jsonl'))}

# Clearer question wording where the market title leans on the series name.
QUESTION = {
 1: "Will Alabama Statewide Amendment 2 (letting county school boards consolidate) pass in the November 3, 2026 election?",
 2: "Will Alaska Ballot Measure 2 (repealing ranked-choice voting and open primaries) pass in the November 3, 2026 election?",
 4: "Will Arizona Proposition 320 (60% classroom spending requirement) pass in the November 3, 2026 election?",
 5: "Will Arkansas Issue 3 / SJR 15 (Economic Development Districts Amendment) pass in the November 3, 2026 election?",
 16: "Will Colorado Amendment 82 (Initiative #177, right to buy natural gas) pass in the November 3, 2026 election?",
 31: "Will Jeffrey Vacirca be nominated for FDA Commissioner before Jan 20, 2029?",
 39: "Will Japan have two consecutive quarters of negative real GDP growth between Jan 1, 2024 and Dec 31, 2026 (IMF data)?",
 40: "Will all U.S.-licensed commercial launch operators combined have more than 11 launches in October 2026?",
 42: "Will Paul McCartney perform at Harry Styles' 30-night Madison Square Garden residency?",
 46: "Will Idaho Proposition 1 (Reproductive Freedom and Privacy Act) pass in the November 3, 2026 election?",
 48: "Will Iowa Constitutional Amendment 1 (two-thirds vote to raise income taxes) pass in the November 3, 2026 election?",
 59: "Will Louisiana's Retirement Debt Funding Amendment (Act 606) pass in the November 2026 election?",
 63: "Will Massachusetts Question 5 (modify the state tax cap law) pass in the November 3, 2026 election?",
 66: "Will at least 30 people have received Neuralink implants before Jan 1, 2027?",
 73: "Will Rhode Island Question 4 (Historical Center & Cultural Grants Bond) pass in the November 3, 2026 election?",
 80: "Will JAY-Z perform at the Super Bowl LXI halftime show on February 14, 2027?",
 17: "Will COMPASS Pathways submit its NDA for COMP360 psilocybin to the FDA before December 1, 2026?",
 70: "Will Oura Health officially announce an IPO before Oct 1, 2026?",
 35: "Will FY2027 funding through at least the 70th day of the fiscal year (all 12 appropriations areas) become law before Oct 1, 2027?",
 32: "Will at least 6 federal judges be confirmed by the U.S. Senate in November 2026?",
 9: "Will Melody Morris finish in 2nd place in Big Brother Season 28?",
 18: "Will the U.S. House adjourn from substantive floor business for its pre-election 2026 recess before Sep 26, 2026?",
 69: "Will New York City's 0% rent adjustment for rent-stabilized leases starting Oct 1, 2026 take legal effect (as reported by the source agencies) before Oct 2, 2026?",
 92: "Will legislation prohibiting the Federal Reserve from studying, developing or issuing a central bank digital currency become law before Jan 1, 2027?",
 25: "Will New Hampshire be first in the 2028 Democratic presidential primary calendar?",
}
POLY_SUFFIX = "\n\nThis question resolves Yes only if the outcome named in the question is the declared winner or event; otherwise No."
def ts(s): return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
def sid(url, n):
    host = urlparse(url).netloc.replace('www.', '').split('.')[0]
    return f"{host}-{n:03d}"

packets, scores, excluded, no_claims = [], [], [], {}
src_counter = 0
for i, c in enumerate(rows):
    key, note = c['event_key'], notes[i]
    if 'drop' in note:
        excluded.append({'event_key': key, 'reason': note['drop']}); continue
    crowd = c['crowd_probability']
    if crowd is None or not 0.03 <= crowd <= 0.97:
        excluded.append({'event_key': key, 'reason': 'crowd outside 3-97% band'}); continue
    snap, cutoff = ts(c['crowd_observed_at_utc']), ts(c['forecast_as_of_utc'])
    url_ids, sources, evidence = {}, [], []
    for cl in note['claims']:
        if cl['url'] not in url_ids:
            src_counter += 1
            url_ids[cl['url']] = sid(cl['url'], src_counter)
            avail = ts(cl['pub'])
            assert snap < avail < cutoff, (i, key, cl['url'], avail)
            basis = 'INFERRED: ' + note['notes'][0] if 'INFERRED' in ' '.join(note['notes']) else 'visible date or page metadata; noon UTC when only a date is shown'
            sources.append({'source_id': url_ids[cl['url']], 'available_utc': avail.isoformat(), 'url': cl['url'],
                            'available_basis': basis, 'excerpt_sha256': hashlib.sha256(cl['excerpt'].encode()).hexdigest()})
        evidence.append({'text': cl['text'], 'source_ids': [url_ids[cl['url']]]})
    if not evidence: no_claims[key] = ' '.join(note['notes'])
    rule = c['rules_text'].strip() + (POLY_SUFFIX if key.startswith('polymarket:') else '')
    q = QUESTION.get(i) or c['market_question'].strip()
    packets.append({'question': q, 'resolution_criteria': rule, 'crowd_probability': crowd,
                    'crowd_observed_at_utc': snap.isoformat(), 'forecast_as_of_utc': cutoff.isoformat(),
                    'evidence': evidence, 'sources': sources, 'event_key': key})
    o = outcomes[key]['outcome']
    assert type(o) is int and o in (0, 1)
    scores.append({'event_key': key, 'family': c['family'], 'outcome': o, 'crowd_probability': crowd})

prior = []
ARCHIVES = ['experiments/teacher_lora/teacher-packets.zip', 'experiments/teacher_lora/updated_dataset/updated_teacher_packets.zip',
            'experiments/teacher_lora/next_fresh_family_holdout/next_fresh_family_holdout.zip',
            'experiments/teacher_lora/expanded_fresh_family_holdout/expanded_fresh_family_holdout.zip',
            'experiments/teacher_lora/fresh_batch_2026_12/fresh_batch_2026_12.zip']
for z in ARCHIVES:
    with zipfile.ZipFile(z) as a:
        for n in a.namelist():
            if n.endswith('scores.jsonl'):
                prior += [json.loads(l) for l in a.read(n).splitlines() if l.strip()]
aliases = {"berlin-state-election-2026": "german-elections-2026", "israel-legislative-election-2026": "israel-elections-2026"}
used = {aliases.get(r['family'], r['family']) for r in prior}
assert not ({p['event_key'] for p in packets} & {r['event_key'] for r in prior}), 'event overlap'
assert not ({aliases.get(s['family'], s['family']) for s in scores} & used), 'family overlap'
assert len({s['family'] for s in scores}) == len(scores), 'duplicate family'

def jl(rs): return ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rs).encode()
pb, sb = jl(packets), jl(scores)
dist = {str(n): sum(len(p['evidence']) == n for p in packets) for n in sorted({len(p['evidence']) for p in packets})}
multi = sum(len(p['evidence']) >= 2 for p in packets)
manifest = {
 'batch': 'fresh_batch_2', 'purpose': 'Frozen claim-count coverage test on unused families (DIAGNOSTIC = frozen_coverage_test), second batch.',
 'candidate_screen': 'experiments/teacher_lora/fresh_batch_2/candidates.jsonl @ 27c7b0e (101 candidates; see screen_manifest.json)',
 'timing_rule': 'Forecast cutoff from the screen. Crowd snapshot at cutoff minus 21 days (last two-sided price at or before it). Evidence limited to sources published after the snapshot and before the cutoff.',
 'outcome_blindness': 'Claims were frozen in curation/claim_notes.jsonl before outcomes_DO_NOT_PROMPT.jsonl was opened by this build. Web search result titles sometimes showed post-cutoff headlines, so the curator was not fully blind.',
 'questions': len(packets), 'families': len(scores), 'multi_claim_packets': multi, 'claim_count_distribution': dist,
 'excluded': excluded, 'no_claim_reasons': no_claims,
 'checked_against': ARCHIVES, 'checked_family_aliases': aliases,
 'limitations': ['Sources are not byte-hashed page captures; excerpt_sha256 hashes the quoted excerpt only.',
                 'Publication time is noon UTC when a page shows only a date; one date is inferred (see available_basis).',
                 'Several claims are second-crowd signals (expert picks, Kalshi rankings, flash PMIs for ISM questions), not direct news.',
                 'Some markets accumulate during the window (judicial confirmations, box office); in-window running totals carry part of the answer.',
                 'Single curator; no second check of claims. Pages were read through a web reader, not archived.'],
 'file_sha256': {'packets.jsonl': hashlib.sha256(pb).hexdigest(), 'scores.jsonl': hashlib.sha256(sb).hexdigest()},
}
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
    for name, data in (('packets.jsonl', pb), ('scores.jsonl', sb), ('manifest.json', json.dumps(manifest, indent=1, ensure_ascii=False).encode())):
        info = zipfile.ZipInfo(name, date_time=(2026, 12, 2, 0, 0, 0)); info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, data)
out = D/'fresh_batch_2.zip'; out.write_bytes(buf.getvalue())
print('questions', len(packets), 'multi', multi, 'dist', dist, 'excluded', len(excluded))
print('sha256', hashlib.sha256(buf.getvalue()).hexdigest())
