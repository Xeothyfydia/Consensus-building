"""Build separate evidence packets and scoring inputs from verified exports."""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import verify_simple_forecasting_events as verifier


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]


def write_jsonl(path, rows):
    path.write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows), encoding='utf-8', newline='\n')


def available(proof):
    kind = proof['availability_kind']
    if kind in ('archived_capture', 'cdx_bound_capture'):
        return dt.datetime.strptime(proof['capture_timestamp'], '%Y%m%d%H%M%S').replace(tzinfo=dt.timezone.utc)
    if kind == 'versioned_public_document':
        return verifier.stamp(proof['available_at_utc'])
    if kind == 'pinned_wiki_revision':
        doc = json.loads((ROOT / proof['payload_file']).read_bytes())
        return verifier.stamp(doc['query']['pages'][str(proof['wiki_page_id'])]['revisions'][0]['timestamp'])
    doc = json.loads((ROOT / proof['commit_metadata_file']).read_bytes())
    commits = doc if isinstance(doc, list) else [doc]
    return verifier.stamp(next(c for c in commits if c['sha'] == proof['commit_sha'])['commit']['committer']['date'])


def packet(row, review):
    fields = ('question', 'resolution_criteria', 'crowd_probability', 'crowd_observed_at_utc', 'forecast_as_of_utc')
    result = {field: row['input'][field] for field in fields}
    cutoff = result['forecast_as_of_utc']
    if verifier.stamp(result['crowd_observed_at_utc']) > verifier.stamp(cutoff):
        raise ValueError('Crowd observation follows cutoff')
    sources = {}
    for proof in review['background_sources']:
        try:
            verifier.check_source(proof, cutoff)
        finally:
            (verifier.CACHE / (proof['payload_sha256'] + '.txt')).unlink(missing_ok=True)
        sources[proof['source_id']] = dict(source_id=proof['source_id'], available_utc=available(proof).isoformat(),
                                          url=proof.get('archive_url', proof['source_url']))
    result['evidence'] = review['background_claims']
    if not result['evidence'] or any(not c['source_ids'] or not set(c['source_ids']) <= sources.keys() for c in result['evidence']):
        raise ValueError('Unsupported background claim')
    result['sources'] = list(sources.values())
    result['event_key'] = row['event_key']
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    base = verifier.OUT
    reviews = {r['event_key']: r for r in json.loads((base / 'event_reviews_DO_NOT_PROMPT.json').read_text(encoding='utf-8'))}
    names = dict(train='train', validation='validation', followup='epoch2_followup_test')
    inputs = {name: base / f'{alias}.jsonl' for name, alias in names.items()}
    splits = {name: read_jsonl(path) for name, path in inputs.items()}
    held_out = {row['family'] for row in splits['followup']}
    excluded = [row['event_key'] for row in splits['train'] if row['family'] in held_out]
    splits['train'] = [row for row in splits['train'] if row['family'] not in held_out]
    families = {name: {row['family'] for row in rows} for name, rows in splits.items()}
    if any(families[a] & families[b] for a, b in (('train', 'validation'), ('train', 'followup'), ('validation', 'followup'))):
        raise ValueError('Event family overlaps experiment splits')
    rejected = []
    counts = {}
    for name, rows in splits.items():
        packets = []
        scores = []
        for row in rows:
            try:
                item = packet(row, reviews[row['event_key']])
            except (KeyError, ValueError, OSError) as exc:
                rejected.append(dict(event_key=row['event_key'], split=name, reason=str(exc)))
                continue
            packets.append(item)
            scores.append(dict(event_key=row['event_key'], family=row['family'], outcome=row['label'],
                               crowd_probability=item['crowd_probability']))
        write_jsonl(args.output / f'{name}_packets.jsonl', packets)
        write_jsonl(args.output / f'{name}_scores.jsonl', scores)
        counts[name] = len(packets)
    manifest = dict(commit=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                    inputs={k: hashlib.sha256(v.read_bytes()).hexdigest() for k, v in inputs.items()},
                    counts=counts, training_overlap_exclusions=excluded, rejected=rejected)
    (args.output / 'provenance.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8', newline='\n')
    if counts['followup'] != len(splits['followup']):
        raise ValueError('All frozen follow-up questions must have packets')


if __name__ == '__main__':
    main()
