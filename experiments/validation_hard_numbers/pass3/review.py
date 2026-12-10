"""Reconcile frozen validation prompts with audited hard-number sidecars."""

from collections import Counter
from datetime import datetime
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys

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


def run_batch(folder, rows, prompts):
    settings = json.loads((folder / "searches.json").read_text())
    facts = read(folder / "sources.jsonl")
    unresolved = {row["checkpoint_id"]: row for row in rows if row["status"] == "unresolved"}
    prior = {row["checkpoint_id"]: row for row in read(LEGACY / "pass2/coverage_pass2.jsonl")}
    coverage, evidence = [], []
    for key, row in unresolved.items():
        question = prior[key]["question"]
        search = settings.get(question)
        if not search:
            continue
        cutoff = min(time(row["as_of_utc"]), time(row["crowd_observed_at_utc"]))
        prompt = normalize(next(message["content"] for message in prompts[key]["messages"]
                                if message["role"] == "user"))
        matched, rejected = [], []
        for fact in facts:
            if fact["question"] != question:
                continue
            reason = None
            if time(fact["published_at_utc"]) >= cutoff or fact["observed"] >= cutoff.date().isoformat():
                reason = "Publication or observation fails the conservative cutoff."
            elif any(normalize(probe) in prompt for probe in fact["duplicates"]):
                reason = "Fact appears in the frozen preflight prompt."
            if reason:
                rejected.append(dict(series=fact["series"], source_url=fact["source_url"], reason=reason))
            else:
                matched.append({k: v for k, v in fact.items() if k not in {"question", "duplicates"}})
        coverage.append(dict(**row, question=question, search=search,
                             pass3_status="qualified" if matched else "no_qualifying_measure",
                             accepted_count=len(matched), rejected=rejected))
        if matched:
            evidence.append(dict(checkpoint_id=key, evidence=matched))
    assert {r["question"] for r in coverage} == settings.keys()
    write(folder / "coverage.jsonl", coverage)
    write(folder / "evidence.jsonl", evidence)
    print(folder.name, len(coverage), len(evidence))



def verify_completed_inventory(rows):
    unresolved = {row["checkpoint_id"] for row in rows if row["status"] == "unresolved"}
    covered, accepted = set(), set()
    artifacts = []
    for folder in sorted(ROOT.glob("batch_*")):
        by_id = {row["checkpoint_id"]: row["evidence"] for row in read(folder / "evidence.jsonl")}
        coverage = read(folder / "coverage.jsonl")
        batch_ids = {row["checkpoint_id"] for row in coverage}
        assert len(batch_ids) == len(coverage)
        assert not covered & batch_ids and by_id.keys() <= batch_ids <= unresolved
        for row in coverage:
            facts = by_id.get(row["checkpoint_id"], [])
            assert len(facts) == row["accepted_count"]
            assert bool(facts) == (row["pass3_status"] == "qualified")
            cutoff = min(time(row["as_of_utc"]), time(row["crowd_observed_at_utc"]))
            assert all(fact["kind"] == "hard_number" and time(fact["published_at_utc"]) < cutoff
                       for fact in facts)
        covered.update(batch_ids)
        accepted.update(by_id)
        artifacts.extend(folder / name for name in ("coverage.jsonl", "evidence.jsonl", "sources.jsonl",
                                                     "searches.json"))
    assert covered == unresolved
    totals = Counter(row["status"] for row in rows)
    summary = dict(checkpoints=len(rows), original_rendered=totals["rendered_hard_numbers"],
                   audited_pass1=totals["audited_pass1"], audited_pass2=totals["audited_pass2"],
                   pass3_reviewed=len(covered), pass3_qualified=len(accepted),
                   total_with_hard_numbers=len(rows) - len(covered - accepted),
                   no_find_ids=sorted(covered - accepted),
                   sha256={str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                           for path in artifacts})
    (ROOT / "manifest.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    rows, prompts = baseline()
    write(ROOT / "inventory.jsonl", rows)
    for name in sys.argv[1:]:
        run_batch(ROOT / name, rows, prompts)
    summary = verify_completed_inventory(rows)
    print({key: value for key, value in summary.items() if key not in {"sha256", "no_find_ids"}})
