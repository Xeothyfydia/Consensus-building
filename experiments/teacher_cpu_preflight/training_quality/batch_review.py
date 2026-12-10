"""Audit and combine dated research against canonical training checkpoints."""
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REASONS = {
    "The lower court distinguished": "separate tariff authority does not measure refund liability",
    "On February 24, 2025, a UN": "UN vote does not measure leaders' participation in talks",
    "In a separate impeachment": "impeachment vote does not measure detention",
    "Before the September 2022 partial": "past denials are not a calibrated indicator of a new declaration",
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
    for batch in (3, 4):
        files.append((political / f"political_international_batch{batch}_dispositions.jsonl",
                      political / f"political_international_batch{batch}_evidence.jsonl"))
    election = ROOT / "timeline_election_remainder"
    for filename in ("house_2024_results_batch1.jsonl", "reused_event_evidence_batch1.jsonl"):
        files.append((election / filename, election / filename))
    for name in ("batch_01_neither", "batch_02_finance", "batch_03_technology", "batch_04_entertainment"):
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
            assert records[key]["split"] == "train" and row["event_key"] == meta["event_key"]
            cutoff = min(datetime.fromisoformat(meta[field]) for field in ("crowd_observed_at_utc", "as_of_utc"))
            assert all(datetime.fromisoformat(row[k]) == datetime.fromisoformat(meta[k]) for k in ("crowd_observed_at_utc", "as_of_utc"))
            kept, withheld = reviewed.get(key, ([], []))
            for f in facts.get(key, []):
                assert datetime.fromisoformat(f["published_at_utc"]) <= datetime.fromisoformat(f["available_at_utc"]) < cutoff
                assert f["source_url"].startswith("https://") and (f.get("verification_note") or f.get("source_quote"))
                reason = next((v for prefix,v in REASONS.items() if f["text"].startswith(prefix)), None)
                prompt = records[key]["messages"][-1]["content"]
                question = next(line for line in prompt.splitlines() if line.startswith("Question:"))
                if f["text"].startswith("In the 2024 presidential election") and any(term in question.lower() for term in ("primary", "nominee", "nomination")):
                    reason = "interparty statewide returns do not measure an intraparty nomination"
                if "district_id" in row:
                    assert (row["district_id"] in question or row["district_id"].replace("-0", "-") in question) and row["district_id"] in f["text"]
                    assert all(format(v["votes"], ",") not in prompt for v in f["value"])
                if f["text"].startswith(("Chalamet was 29", "The Academy previously nominated", "Ankara was designated", "The April 2026 US indictment", "FEC Form 2 names")):
                    f = dict(f, kind="state_fact")
                if any(f["text"] == prior["text"] or (f.get("value") and f.get("value") == prior.get("value") and f["source_url"] == prior["source_url"]) for prior in kept):
                    reason = "duplicate evidence for this checkpoint"
                if reason:
                    withheld.append(reason)
                else:
                    kept.append(f)
            reviewed[key] = (kept, withheld)
    return reviewed
