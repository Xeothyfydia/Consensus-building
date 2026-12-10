"""Reconcile frozen validation prompts with audited hard-number sidecars."""

from collections import Counter
from datetime import datetime
import gzip
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
LEGACY = ROOT.parent


def read(path, opener=open):
    with opener(path, "rt") as stream:
        return [json.loads(line) for line in stream]


def write(path, rows):
    path.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows))


def time(value):
    return datetime.fromisoformat(value)


def normalize(text):
    return re.sub(r"[^\w]+", " ", text.casefold())


def baseline():
    frozen_inputs = ROOT.parents[1] / "teacher_cpu_preflight/inputs.jsonl.gz"
    prompts = {row["checkpoint_id"]: row for row in read(frozen_inputs, gzip.open)
               if row["split"] == "validation"}
    pass_one = read(LEGACY / "evidence.jsonl")
    pass_two = read(LEGACY / "pass2/evidence_pass2.jsonl")
    audit_one = {(row["source_quote"], url)
                 for row in read(LEGACY / "source_audit.jsonl") if row["verified"]
                 for url in row["source_urls"]}
    audit_two = {(row["url"], row["claim"]) for row in read(LEGACY / "pass2/audit.jsonl")}
    for row in pass_one:
        assert all((fact["source_quote"], fact["source_url"]) in audit_one
                   for fact in row["evidence"])
    for row in pass_two:
        assert all((fact["source_url"], fact["text"]) in audit_two for fact in row["evidence"])
    first = {row["checkpoint_id"]: row["evidence"] for row in pass_one}
    second = {row["checkpoint_id"]: row["evidence"] for row in pass_two}
    assert len(prompts) == 499 and len(first) == 366 and len(second) == 86
    assert not first.keys() & second.keys()
    prior_review = {row["checkpoint_id"]: row for row in read(LEGACY / "coverage.jsonl")}
    assert len(prior_review) == 489
    rows = []
    for key, prompt in prompts.items():
        sources = first.get(key, second.get(key, []))
        review = prior_review.get(key)
        if sources:
            cutoff = min(time(review["crowd_observed_at_utc"]), time(prompt["as_of_utc"]))
            assert all(time(fact["published_at_utc"]) < cutoff for fact in sources)
        accepted = "audited_pass1" if key in first else "audited_pass2" if key in second else None
        rendered = prompt["evidence_class"] == "hard_numbers"
        rows.append(dict(checkpoint_id=key, domain=prompt["domain"], family=prompt["family"],
                         as_of_utc=prompt["as_of_utc"],
                         crowd_observed_at_utc=review["crowd_observed_at_utc"] if review else None,
                         rendered_class=prompt["evidence_class"],
                         audited_sidecar=accepted,
                         status=accepted or ("rendered_hard_numbers" if rendered else "unresolved")))
    assert sum(row["status"] == "unresolved" for row in rows) == 37
    return rows, prompts


if __name__ == "__main__":
    rows, _ = baseline()
    write(ROOT / "inventory.jsonl", rows)
    print(dict(Counter(row["status"] for row in rows)))
