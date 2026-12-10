"""Join reviewed historical facts to the nonpolitical training gaps."""
import argparse
import collections
from datetime import datetime
import gzip
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent


def load(path, opener=open):
    with opener(path, "rt") as stream:
        return list(map(json.loads, stream))


def timestamp(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def write(path, records):
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records))


def normalized(text):
    return re.sub(r"[^\w]+", " ", text.casefold())


def main(batch):
    meta = {r["checkpoint_id"]: r for r in load(ROOT / "quote_timestamps.jsonl")}
    assert len(meta) == 246
    baseline = load(ROOT.parent / "training_quality/train.jsonl.gz", gzip.open)
    records = {r["checkpoint_id"]: r for r in baseline if r["checkpoint_id"] in meta}
    assert len(records) == 246
    folder = ROOT / batch
    settings = json.loads((folder / "review.json").read_text())
    examined = settings["searches"]
    facts = load(folder / "sources.jsonl")
    evidence, coverage = [], []
    for key, row in records.items():
        if row["evidence_class"] != settings["original_class"]:
            continue
        if row["family"] not in examined:
            continue
        assert row["split"] == "train" and row["domain"] == "nonpolitical"
        cutoff = min(timestamp(meta[key][field]) for field in ("as_of_utc", "crowd_observed_at_utc"))
        prompt = row["messages"][-1]["content"]
        question = re.search(r"(?m)^Question: (.*)$", prompt)[1]
        new_facts = {}
        rejected = []
        for fact in facts:
            if row["family"] != fact["family"] or not re.search(fact["question"], question, re.I):
                continue
            reason = None
            proof = timestamp(fact["available_at_utc"])
            published = timestamp(fact["published_at_utc"])
            assert published <= proof and fact["source_url"].startswith("https://")
            if proof >= cutoff or fact["observed"] >= cutoff.date().isoformat():
                reason = "post-cutoff publication or observation"
            elif fact.get("expires_on", "9999-12-31") < cutoff.date().isoformat():
                reason = "superseded or stale for this cutoff"
            elif fact.get("date_match", cutoff.date().isoformat()) != cutoff.date().isoformat():
                continue
            elif any(normalized(token) in normalized(prompt) for token in fact["duplicate_probes"]):
                reason = "same fact appears in frozen prompt"
            if reason:
                rejected.append({"series": fact["series"], "source_url": fact["source_url"], "reason": reason})
                continue
            prior = new_facts.get(fact["series"])
            if prior is None or fact["available_at_utc"] > prior["available_at_utc"]:
                new_facts[fact["series"]] = {k:v for k,v in fact.items()
                    if k not in ("family", "question", "duplicate_probes", "expires_on", "date_match")}
        accepted = list(new_facts.values())
        if accepted:
            evidence.append({"checkpoint_id":key,"evidence":accepted})
        status = ("hard_numbers" if any(x["kind"]=="hard_number" for x in accepted)
                  else "dated_fallback" if accepted else "no_find")
        coverage.append({**meta[key], "family":row["family"],"question":question,
                         "original_class":row["evidence_class"],"status":status,
                         "evidence_count":len(accepted),"search_notes":examined[row["family"]],
                         "rejected_candidates":rejected})
    assert len(coverage) == settings["expected"]
    write(folder / "evidence.jsonl", evidence)
    write(folder / "coverage.jsonl", coverage)
    print(batch, dict(collections.Counter(row["status"] for row in coverage)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("batch")
    main(parser.parse_args().batch)
