"""Audit the two nonpolitical batches at fe06262 and political batch fcd821a."""
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REASONS = {
    "The Senate confirmed Pete": "appointment vote does not measure likelihood of early departure",
    "The Senate confirmed Kashyap": "appointment vote does not measure likelihood of early departure",
    "In its final report on Venezuela": "election tally does not measure Machado's return to Venezuela",
    "While in opposition in Marseille": "petition signatures for a school proposal are not electoral support",
    "OpenAI’s October ownership": "aggregate ownership does not establish Altman’s individual stake or departure risk",
    "On March 31 Google announced": "variant pricing does not measure the next major release schedule",
    "Mexico Business News": "nominal-account breakdown is ambiguous for the real GDP target",
    "The Senate confirmed Jerome": "historical confirmation margin for a different nominee",
    "Variety reported Discord": "monthly users alone do not establish an IPO timetable",
    "Fannie Mae reported": "earnings alone do not establish progress toward a listing",
    "Freddie Mac reported": "earnings alone do not establish progress toward a listing",
    "Stripe disclosed USD 1.4": "payment volume alone does not establish progress toward a listing",
}

def read(path):
    return list(map(json.loads, path.read_text().splitlines()))

def review(records, canonical):
    political = ROOT / "timeline_only_political_research"
    files = [(political / "political_international_batch2_dispositions.jsonl",
              political / "political_international_batch2_evidence.jsonl")]
    for name in ("batch_01_neither", "batch_02_finance", "batch_03_technology"):
        folder = ROOT / "nonpolitical_train_research" / name
        files.append((folder / "coverage.jsonl", folder / "evidence.jsonl"))
    reviewed = {}
    for coverage, evidence in files:
        rows = read(evidence)
        facts = {row["checkpoint_id"]: row["evidence"] for row in rows}
        dispositions = read(coverage)
        assert len(facts) == len(rows) and facts.keys() <= {r["checkpoint_id"] for r in dispositions}
        for row in dispositions:
            key = row["checkpoint_id"]
            meta = canonical[key]
            assert key not in reviewed and records[key]["split"] == "train"
            cutoff = min(datetime.fromisoformat(meta[field]) for field in ("crowd_observed_at_utc", "as_of_utc"))
            assert all(datetime.fromisoformat(row[k]) == datetime.fromisoformat(meta[k]) for k in ("crowd_observed_at_utc", "as_of_utc"))
            kept, withheld = [], []
            for f in facts.get(key, []):
                assert datetime.fromisoformat(f["published_at_utc"]) <= datetime.fromisoformat(f["available_at_utc"]) < cutoff
                assert f["source_url"].startswith("https://") and f["verification_note"]
                reason = next((v for prefix,v in REASONS.items() if f["text"].startswith(prefix)), None)
                if reason:
                    withheld.append(reason)
                else:
                    kept.append(f)
            reviewed[key] = (kept, withheld)
    assert len(reviewed) == 205
    return reviewed
