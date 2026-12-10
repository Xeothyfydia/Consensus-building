"""Build the eight-checkpoint follow-up from blinded validation inputs."""

import gzip
import json
from datetime import datetime
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def read(path, opener=open):
    with opener(path, "rt") as stream:
        return [json.loads(line) for line in stream]


def write(name, rows):
    (ROOT / name).write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))


def normalized(text):
    return re.sub(r"[^\w]+", " ", text.casefold())


def main():
    previous = ROOT.parent / "pass3"
    outstanding = set(json.loads((previous / "manifest.json").read_text())["no_find_ids"])
    rows = {r["checkpoint_id"]: r for r in read(previous / "batch_02_diplomacy/coverage.jsonl")
            if r["checkpoint_id"] in outstanding}
    dataset = ROOT.parents[1] / "teacher_cpu_preflight/inputs.jsonl.gz"
    prompts = {r["checkpoint_id"]: r for r in read(dataset, gzip.open)
               if r["split"] == "validation" and r["checkpoint_id"] in outstanding}
    searches = json.loads((ROOT / "searches.json").read_text())
    facts = {r["checkpoint_id"]: r for r in read(ROOT / "sources.jsonl")}
    assert rows.keys() == prompts.keys() == outstanding and facts.keys() <= outstanding
    coverage, evidence = [], []
    for key, previous_row in rows.items():
        cutoff = min(datetime.fromisoformat(previous_row[field])
                     for field in ("as_of_utc", "crowd_observed_at_utc"))
        candidate = facts.get(key)
        fact = None
        if candidate:
            fact = candidate["fact"]
            assert datetime.fromisoformat(fact["published_at_utc"]) < cutoff
            assert fact["observed"] < cutoff.date().isoformat()
            prompt = normalized(next(m["content"] for m in prompts[key]["messages"]
                                     if m["role"] == "user"))
            assert all(normalized(probe) not in prompt for probe in candidate["duplicate_probes"])
            evidence.append(dict(checkpoint_id=key, evidence=[fact]))
        coverage.append(dict(
            checkpoint_id=key, question=previous_row["question"],
            as_of_utc=previous_row["as_of_utc"],
            crowd_observed_at_utc=previous_row["crowd_observed_at_utc"],
            status="qualified" if fact else "no_qualifying_measure",
            search=searches["blockade" if candidate else "yemen"],
            source_url=fact["source_url"] if fact else None,
        ))
    assert len(coverage) == 8
    write("coverage.jsonl", coverage)
    write("evidence.jsonl", evidence)
    print(f"Reviewed {len(coverage)} gaps and qualified {len(evidence)}.")


if __name__ == "__main__":
    main()
