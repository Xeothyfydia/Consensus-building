"""Build fresh batch 3. Run from repo root: python3 -I experiments/teacher_lora/fresh_batch_3/build_batch.py

Inputs: candidates.jsonl (screen), curation/claim_notes.jsonl (claims, indexed by candidate row),
outcomes_DO_NOT_PROMPT.jsonl (read only here, never printed).
"""
import json, zipfile, hashlib, io, datetime as dt
from pathlib import Path
from urllib.parse import urlparse
D = Path('experiments/teacher_lora/fresh_batch_3')
rows = [json.loads(l) for l in open(D/'candidates.jsonl')]
notes = {}
for l in open(D/'curation/claim_notes.jsonl'):
    r = json.loads(l); notes[r['i']] = r
assert sorted(notes) == list(range(len(rows))), 'every candidate needs a curation row'
outcomes = {r['event_key']: r for r in map(json.loads, open(D/'outcomes_DO_NOT_PROMPT.jsonl'))}

# Clearer question wording where the market title leans on the series name or a Yes subtitle.
QUESTION = {
 2: "Will DICK'S Sporting Goods report Q3 2026 comparable sales growth between 3% and 4%?",
 9: "Will Nechirvan Barzani be out as President of the Kurdistan Region of Iraq (per the market's deadline)?",
 12: "Will Target report Q3 2026 comparable sales growth between 3% and 5%?",
 14: "Will Walmart report Q3 US comparable sales growth (ex-fuel) between 4% and 5.5%?",
 21: "Will Jay Clayton be the next person to serve as Trump's Director of National Intelligence (before Jan 20, 2029)?",
 23: "Will Dua Lipa and Callum Turner's wedding take place in the United States (before Jan 1, 2030)?",
 25: "Will Microsoft be the next company subject to a new FTC enforcement action?",
 27: "Will exactly 1 U.S. House Representative be expelled before June 2026?",
 29: "Will Celinee Santos win La Casa de los Famosos season 6?",
 33: "Will Oklo achieve nuclear criticality before Aug 1, 2026?",
 34: "Will Oklahoma State Question 832 (the $15 minimum wage initiative) pass?",
 35: "Will Pacha New York's official opening weekend happen before Jun 22, 2026?",
 37: "Will Ariana Grande's album 'petal' be at least 40 minutes long?",
 38: "Will Christopher Nolan's The Odyssey have a runtime of at least 175 minutes (2h 55m)?",
 39: "Will exactly 0 bills be signed into law in August 2026?",
 40: "Will there be more than 10 fewer federal agencies on July 4, 2026 than on Jan 16, 2025?",
 45: "Will Beam Therapeutics submit a BLA for risto-cel to the FDA before Dec 1, 2026?",
 48: "Will Ana Tijoux perform at Macklemore's Free Palestine Tour 2026?",
 54: "Will President Trump give a qualifying address to the nation before Dec 1, 2026 (reported by at least four named source agencies)?",
 56: "Will more than 325,000 gonorrhea cases be reported in the United States for 2026?",
 57: "Will more than 3 human H5N1 cases be reported in the United States for 2026?",
}
# Screen family labels that name the wrong artist; corrected before the overlap check.
FAMILY = {37: 'ariana-grande-petal-album-2026', 48: 'macklemore-free-palestine-tour-2026'}
POLY_SUFFIX = "\n\nThis question resolves Yes only if the outcome named in the question is the declared winner or event; otherwise No."
def ts(s): return dt.datetime.fromisoformat(s.replace('Z', '+00:00'))
def sid(url, n):
    host = urlparse(url).netloc.replace('www.', '').split('.')[0]
    return f"{host}-{n:03d}"

aliases = {"berlin-state-election-2026": "german-elections-2026", "israel-legislative-election-2026": "israel-elections-2026",
           # Same NY Fed Q3 household credit release family as a used question.
           "us-credit-card-delinquency-q3-2026": "us-household-debt-credit-2026-q3",
           # Comey was one of the opponents in the used May 2026 charges family.
           "comey-charges-2026": "trump-political-opponent-charged-may-2026"}
ALIAS_DROP = {k for k in aliases if k not in ('berlin-state-election-2026', 'israel-legislative-election-2026')}
packets, scores, excluded, no_claims = [], [], [], {}
src_counter = 0
for i, c in enumerate(rows):
    key, note = c['event_key'], notes[i]
    if 'drop' in note:
        excluded.append({'event_key': key, 'reason': note['drop']}); continue
    if c['family'] in ALIAS_DROP:
        excluded.append({'event_key': key, 'reason': f"family overlaps used family {aliases[c['family']]}"}); continue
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
    scores.append({'event_key': key, 'family': FAMILY.get(i, c['family']), 'outcome': o, 'crowd_probability': crowd})

prior = []
ARCHIVES = ['experiments/teacher_lora/teacher-packets.zip', 'experiments/teacher_lora/updated_dataset/updated_teacher_packets.zip',
            'experiments/teacher_lora/next_fresh_family_holdout/next_fresh_family_holdout.zip',
            'experiments/teacher_lora/expanded_fresh_family_holdout/expanded_fresh_family_holdout.zip',
            'experiments/teacher_lora/fresh_batch_2026_12/fresh_batch_2026_12.zip',
            'experiments/teacher_lora/fresh_batch_2/fresh_batch_2.zip']
for z in ARCHIVES:
    with zipfile.ZipFile(z) as a:
        for n in a.namelist():
            if n.endswith('scores.jsonl'):
                prior += [json.loads(l) for l in a.read(n).splitlines() if l.strip()]
# LoRA training rows (news_training.zip) count as used families too.
with zipfile.ZipFile('experiments/teacher_lora/news_training/news_training.zip') as a:
    for n in ('train_labels.jsonl', 'validation_labels.jsonl'):
        prior += [{'event_key': r['event_key'], 'family': r['family']} for r in map(json.loads, a.read(n).splitlines()) if r]
ARCHIVES.append('experiments/teacher_lora/news_training/news_training.zip')
used = {aliases.get(r['family'], r['family']) for r in prior}
assert not ({p['event_key'] for p in packets} & {r['event_key'] for r in prior}), 'event overlap'
assert not ({aliases.get(s['family'], s['family']) for s in scores} & used), 'family overlap'
assert len({s['family'] for s in scores}) == len(scores), 'duplicate family'

def jl(rs): return ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rs).encode()
pb, sb = jl(packets), jl(scores)
dist = {str(n): sum(len(p['evidence']) == n for p in packets) for n in sorted({len(p['evidence']) for p in packets})}
multi = sum(len(p['evidence']) >= 2 for p in packets)
manifest = {
 'batch': 'fresh_batch_3', 'purpose': 'Frozen claim-count coverage test on unused families (DIAGNOSTIC = frozen_coverage_test), third batch; also the held-out test for any LoRA retrained on news_training.zip.',
 'candidate_screen': 'experiments/teacher_lora/fresh_batch_3/candidates.jsonl (59 candidates; see screen_manifest.json)',
 'timing_rule': 'Forecast cutoff from the screen. Crowd snapshot at cutoff minus 21 days (last two-sided price at or before it). Evidence limited to sources published after the snapshot and before the cutoff.',
 'outcome_blindness': 'Claims were frozen in curation/claim_notes.jsonl before outcomes_DO_NOT_PROMPT.jsonl was opened by this build. Web search result titles sometimes showed post-cutoff headlines, so the curator was not fully blind.',
 'questions': len(packets), 'families': len(scores), 'multi_claim_packets': multi, 'claim_count_distribution': dist,
 'excluded': excluded, 'no_claim_reasons': no_claims,
 'checked_against': ARCHIVES, 'checked_family_aliases': aliases,
 'limitations': ['Sources are not byte-hashed page captures; excerpt_sha256 hashes the quoted excerpt only.',
                 'Publication time is noon UTC when a page shows only a date; one date is inferred (see available_basis).',
                 'Several claims are analyst previews or forecasts (earnings previews, Adobe and Salesforce holiday forecasts), not direct news.',
                 'Two questions were dropped conservatively because a deciding release may have fallen inside the window (business applications, H5N1 count).',
                 'Some markets accumulate during the window (judicial confirmations, box office); in-window running totals carry part of the answer.',
                 'Single curator; no second check of claims. Pages were read through a web reader, not archived.'],
 'file_sha256': {'packets.jsonl': hashlib.sha256(pb).hexdigest(), 'scores.jsonl': hashlib.sha256(sb).hexdigest()},
}
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
    for name, data in (('packets.jsonl', pb), ('scores.jsonl', sb), ('manifest.json', json.dumps(manifest, indent=1, ensure_ascii=False).encode())):
        info = zipfile.ZipInfo(name, date_time=(2026, 12, 3, 0, 0, 0)); info.compress_type = zipfile.ZIP_DEFLATED
        z.writestr(info, data)
out = D/'fresh_batch_3.zip'; out.write_bytes(buf.getvalue())
print('questions', len(packets), 'multi', multi, 'dist', dist, 'excluded', len(excluded))
print('sha256', hashlib.sha256(buf.getvalue()).hexdigest())
