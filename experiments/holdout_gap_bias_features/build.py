"""Render derived features and dispositions for the five outstanding validation IDs."""

from datetime import datetime
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def write_jsonl(name, rows):
    (ROOT / name).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))


def main():
    coverage = ROOT.parent / "validation_hard_numbers/pass4/coverage.jsonl"
    gaps = [r for r in read_jsonl(coverage) if r["status"] == "no_qualifying_measure"]
    source = json.loads((ROOT / "source.json").read_text())
    published = datetime.fromisoformat(source["published_at_utc"])
    agents = source["named_entities"]
    observed = datetime.fromisoformat(source["observed"]).date()
    research = json.loads((ROOT / "review.json").read_text())
    features, dispositions = [], []
    assert len(gaps) == 5 and len(agents) == len(set(agents))
    for gap in gaps:
        quote = datetime.fromisoformat(gap["crowd_observed_at_utc"])
        checkpoint = datetime.fromisoformat(gap["as_of_utc"])
        assert observed <= published.date() and published < min(quote, checkpoint)
        key = gap["checkpoint_id"]
        features.append(dict(checkpoint_id=key, split="validation", scope="bias_check_only",
                             as_of_utc=gap["as_of_utc"], crowd_observed_at_utc=gap["crowd_observed_at_utc"],
                             source_id=source["source_id"], features=[
                                 dict(name="named_diplomatic_mediation_entities", value=len(set(agents)),
                                      unit="entities", formula="count(distinct source.named_entities)",
                                      inputs=agents),
                                 dict(name="joint_statement_age_at_quote", value=(quote.date() - observed).days,
                                      unit="calendar days", formula="UTC date(crowd_observed_at_utc) - source.observed",
                                      inputs=[quote.date().isoformat(), observed.isoformat()]),
                             ]))
        dispositions.append(dict(checkpoint_id=key, split="validation",
                                 direct_status="no_qualifying_direct_hard_number",
                                 derived_status="derived_numeric_features_for_bias_check",
                                 search_notes=research["validation_search"]))
    write_jsonl("derived_features.jsonl", features)
    write_jsonl("dispositions.jsonl", dispositions)


if __name__ == "__main__":
    main()
