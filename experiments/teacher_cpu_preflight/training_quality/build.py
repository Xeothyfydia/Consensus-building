"""Build the CPU dataset revision using c71f235 full/checkpoints.jsonl as argument."""
import csv
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent

def main(canonical_file):
    with canonical_file.open() as stream:
        canonical = {r["checkpoint_id"]: r for r in map(json.loads, stream) if r["split"] == "train"}
    with gzip.open(HERE.parent/"enriched_training/train.jsonl.gz", "rt") as stream:
        records = list(map(json.loads, stream))
    assert len(records) == len(canonical) == 2071
    assert {r["checkpoint_id"] for r in records} == set(canonical)
    evidence = defaultdict(list)
    for item in json.loads((HERE/"publisher_evidence.json").read_text()):
        evidence[item["family"]].append(item)
    with (HERE/"reporting_corrections.csv").open() as stream:
        corrections = {r["checkpoint_id"]: r for r in csv.DictReader(stream)}
    house = {}
    path = HERE.parent / "timeline_only_political_research/house_evidence_batch1.jsonl"
    for row in map(json.loads, path.read_text().splitlines()):
        key = row["checkpoint_id"]
        fact, = row["evidence"]
        assert key in canonical and key not in house
        house[key] = fact
    decisions = json.loads((HERE / "international_batch1_audit.json").read_text())
    batch = HERE.parent / "timeline_only_political_research/political_international_batch1_evidence.jsonl"
    international = {row["checkpoint_id"]: row["evidence"][0] for row in map(json.loads, batch.read_text().splitlines())
                     if decisions[row["checkpoint_id"]] == "accepted"}
    from batch_review import review
    reviewed = review({r["checkpoint_id"]: r for r in records}, canonical)
    batch_audit = {}
    additions = []
    for r in records:
        key = r["checkpoint_id"]
        meta = canonical[key]
        assert meta["crowd_probability"] == r["crowd_probability"] and meta["as_of_utc"] == r["as_of_utc"]
        if key in corrections:
            fix = corrections[key]
            assert (r["family"],r["domain"]) == (fix["original_family"],fix["original_domain"])
            r.update(family=fix["reporting_family"],domain=fix["reporting_domain"])
        if r["evidence_class"] == "hard_numbers":
            continue
        cutoff = min(datetime.fromisoformat(meta[f]) for f in ("as_of_utc","crowd_observed_at_utc"))
        eligible = [item for item in evidence[r["family"]] if datetime.fromisoformat(item["available_by_utc"]) < cutoff
                    and ("use_before_utc" not in item or datetime.fromisoformat(meta["as_of_utc"]) < datetime.fromisoformat(item["use_before_utc"]))
                    and ("event_keys" not in item or r["event_key"] in item["event_keys"])]
        if key in house:
            fact = house[key]
            assert not eligible and r["evidence_class"] == "timeline_only"
            assert datetime.fromisoformat(fact["published_at_utc"]) <= datetime.fromisoformat(fact["available_at_utc"]) < cutoff
            eligible.append(dict(text=fact["text"], available_by_utc=fact["available_at_utc"],
                                 sources=[{"url": fact["source_url"]}],
                                 timeline_exclude_regex="|".join(r"(?<![0-9])" + re.escape(n) + r"(?![0-9])"
                                     for v in fact["value"] for n in (str(v["votes"]), format(v["votes"], ",")))))
        if key in international:
            fact = international[key]
            assert not eligible and r["evidence_class"] == "timeline_only"
            assert datetime.fromisoformat(fact["available_at_utc"]) < cutoff
            eligible.append(dict(text=fact["text"], available_by_utc=fact["available_at_utc"],
                                 sources=[{"url": fact["source_url"]}]))
        if key in reviewed:
            kept, withheld = reviewed[key]
            assert r["evidence_class"] in {"timeline_only", "neither"}
            eligible = []  # These IDs had no eligible novel publisher fact in the preceding build.
            batch_audit[key] = dict(accepted=len(kept), withheld=withheld,
                                    hard_numbers=any(f["kind"] == "hard_number" for f in kept))
            if kept:
                eligible.append(dict(text=" ".join(f["text"] for f in kept),
                                     available_by_utc=max(f["available_at_utc"] for f in kept),
                                     sources=[{"url": f["source_url"]} for f in kept]))
        if not eligible:
            continue
        item = max(eligible, key=lambda e: e["available_by_utc"])
        if r["evidence_class"] == "timeline_only" and key not in international and key not in reviewed:
            duplicate_pattern = item.get("timeline_exclude_regex")
            timeline = r["messages"][-1]["content"].partition("Timeline (oldest first):")[2].partition("\nAs of ")[0]
            if not duplicate_pattern or re.search(duplicate_pattern, timeline):
                continue
        user = r["messages"][-1]
        marker = "The crowd probability for Yes is "
        assert user["role"] == "user" and user["content"].count(marker) == 1
        urls = ", ".join(dict.fromkeys(source["url"] for source in item["sources"]))
        block = f"Additional dated evidence:\n- {item['text']} (available by {item['available_by_utc']}; sources {urls})\n\n"
        user["content"] = user["content"].replace(marker,block+marker)
        if key in batch_audit and not batch_audit[key]["hard_numbers"]:
            if r["evidence_class"] == "neither":
                r["evidence_class"] = "dated_fallback"
        else:
            r["evidence_class"] = "hard_numbers"
        additions.append(key)
    assert set(house) | set(international) <= set(additions)
    with (HERE/"train.jsonl.gz").open("wb") as raw, gzip.GzipFile(fileobj=raw,mode="wb",mtime=0) as output:
        for r in records:
            output.write((json.dumps(r,ensure_ascii=False)+"\n").encode())
    (HERE/"batch_review.json").write_text(json.dumps(batch_audit, indent=2)+"\n")
    counts = Counter((r["domain"],r["evidence_class"]) for r in records)
    report = dict(added_evidence_ids=additions,coverage={f"{d}/{c}":n for (d,c),n in sorted(counts.items())})
    (HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n")

if __name__ == "__main__":
    main(Path(sys.argv[1]))
