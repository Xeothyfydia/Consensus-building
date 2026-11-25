"""Export a standalone BTF-3 binary dataset for SOTA forecast adjustment."""
import collections
import datetime as dt
import gzip
import hashlib
import io
import json
import math

import duckdb

from build_btf3_corpus import CACHE, FILES, REVISION, ROOT

SOURCE = 'btf3_binary_questions_and_forecasts.parquet'
OUT = ROOT / 'training_data/btf3_sota_v1'
FIELDS = (
    'question_id', 'question', 'resolution_criteria', 'background', 'present_date',
    'date_cutoff_end', 'expected_resolution_date', 'resolution',
    'sota_forecast_probability', 'sota_summary_rationale',
)


def timestamp(value):
    date = dt.datetime.fromisoformat(value)
    if date.tzinfo is None:
        date = date.replace(tzinfo=dt.timezone.utc)
    return date.astimezone(dt.timezone.utc).isoformat()


def main():
    source = CACHE / SOURCE
    with source.open('rb') as stream:
        checksum = hashlib.file_digest(stream, 'sha256').hexdigest()
    if checksum != FILES[SOURCE]:
        raise ValueError('BTF-3 binary parquet does not match pinned checksum')
    with duckdb.connect() as db:
        rows = db.execute(f"SELECT {', '.join(FIELDS)} FROM read_parquet(?) ORDER BY question_id",
                          [str(source)]).fetchall()

    OUT.mkdir(parents=True, exist_ok=True)
    export = OUT / 'examples.jsonl.gz'
    excluded = collections.Counter()
    totals = collections.Counter()
    ids = set()
    with export.open('wb') as binary:
        with gzip.GzipFile(filename='', fileobj=binary, mode='wb', mtime=0) as compressed:
            with io.TextIOWrapper(compressed, encoding='utf-8', newline='\n') as output:
                for qid, question, rules, background, present, window_end, expected, outcome, prob, rationale in rows:
                    if not qid or qid in ids:
                        raise ValueError(f'Missing or duplicate BTF-3 question ID: {qid}')
                    ids.add(qid)
                    if prob is None or not rationale or not rationale.strip():
                        excluded['missing_sota_probability_or_rationale'] += 1
                        continue
                    if not math.isfinite(prob) or not 0 <= prob <= 100:
                        raise ValueError(f'Invalid SOTA probability for {qid}')
                    if outcome not in (0, 1):
                        excluded['missing_binary_outcome'] += 1
                        continue
                    if not all(x and x.strip() for x in (question, rules, background, present, window_end, expected)):
                        excluded['missing_question_context'] += 1
                        continue
                    cutoff = timestamp(window_end)
                    reference = timestamp(present)
                    if reference > cutoff or cutoff >= timestamp(expected):
                        excluded['inconsistent_provider_dates'] += 1
                        continue
                    event_key = f'btf3:{qid}'
                    p = prob / 100
                    entry = {
                        'event_key': event_key,
                        'crowd_probability': p,
                        'input': {
                            'event_key': event_key,
                            'question': question,
                            'resolution_criteria': rules,
                            'event_details': background,
                            'analysis': rationale,
                            'crowd_probability': p,
                            'crowd_source': 'btf3_sota_ai',
                            'forecast_as_of_utc': cutoff,
                            'provider_present_date_utc': reference,
                        },
                        'label': int(outcome),
                    }
                    output.write(json.dumps(entry, ensure_ascii=False, allow_nan=False) + '\n')
                    totals['examples'] += 1
                    totals['yes' if outcome else 'no'] += 1
                    if p in (0, 1):
                        totals['endpoint_probabilities'] += 1
    manifest = {
        'dataset': 'futuresearch-ai/BTF-3',
        'configuration': 'binary',
        'revision': REVISION,
        'parquet_sha256': checksum,
        'license': 'CC-BY-NC-4.0',
        'source_rows': len(rows),
        'export_counts': dict(totals),
        'excluded': dict(excluded),
        'split_status': 'unsplit_same_event_grouping_required',
        'analysis_source': 'sota_summary_rationale',
        'crowd_probability_source': 'sota_forecast_probability / 100',
        'baseline_kind': 'single proprietary AI forecaster',
        'label_source': 'provider resolution',
        'export_sha256': hashlib.sha256(export.read_bytes()).hexdigest(),
    }
    (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(manifest, indent=2))


if __name__ == '__main__':
    main()
