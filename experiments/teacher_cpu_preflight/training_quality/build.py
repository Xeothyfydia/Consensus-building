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
        if not eligible:
            continue
        item = max(eligible, key=lambda e: e["available_by_utc"])
        if r["evidence_class"] == "timeline_only":
            duplicate_pattern = item.get("timeline_exclude_regex")
            if not duplicate_pattern or re.search(duplicate_pattern, r["messages"][-1]["content"]):
                continue
        user = r["messages"][-1]
        marker = "The crowd probability for Yes is "
        assert user["role"] == "user" and user["content"].count(marker) == 1
        urls = ", ".join(dict.fromkeys(source["url"] for source in item["sources"]))
        block = f"Additional dated evidence:\n- {item['text']} (available by {item['available_by_utc']}; sources {urls})\n\n"
        user["content"] = user["content"].replace(marker,block+marker)
        r["evidence_class"] = "hard_numbers"
        additions.append(key)
    with (HERE/"train.jsonl.gz").open("wb") as raw, gzip.GzipFile(fileobj=raw,mode="wb",mtime=0) as output:
        for r in records:
            output.write((json.dumps(r,ensure_ascii=False)+"\n").encode())
    counts = Counter((r["domain"],r["evidence_class"]) for r in records)
    report = dict(added_evidence_ids=additions,coverage={f"{d}/{c}":n for (d,c),n in sorted(counts.items())})
    (HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n")

if __name__ == "__main__":
    main(Path(sys.argv[1]))
