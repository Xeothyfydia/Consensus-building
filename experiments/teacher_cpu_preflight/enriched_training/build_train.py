"""Build the versioned training inputs from the frozen preflight and audited evidence."""
import gzip
import hashlib
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

OUT = Path(__file__).resolve().parent
BASE = OUT.parent
SOURCE = BASE / "political_train_173"

def records(path):
    with path.open(encoding="utf-8") as stream:
        return list(map(json.loads, stream))

def build():
    coverage = records(SOURCE / "coverage_by_checkpoint.jsonl")
    expected = {r["checkpoint_id"]: r for r in coverage if r["status"] == "hard_number_added"}
    assert len(expected) == 148
    facts = defaultdict(dict)
    for group in records(SOURCE / "evidence_by_event.jsonl"):
        for e in group["evidence"]:
            for key in e["checkpoint_ids"]:
                row = expected[key]
                assert row["event_key"] == group["event_key"]
                cutoff = min(datetime.fromisoformat(row[f]) for f in ("crowd_observed_at_utc","as_of_utc"))
                assert all(datetime.fromisoformat(e[f]) < cutoff for f in ("published_at_utc","available_at_utc"))
                facts[key][e["evidence_id"]] = f"{e['text']} (available {e['available_at_utc']}; source {e['source_url']})"
    assert facts.keys() == expected.keys()
    frozen = BASE / "inputs.jsonl.gz"
    with gzip.open(frozen, "rt", encoding="utf-8") as stream:
        training = [r for r in map(json.loads, stream) if r["split"] == "train"]
    assert len(training) == len({r["checkpoint_id"] for r in training}) == 2071
    for r in training:
        key = r["checkpoint_id"]
        if key not in expected:
            continue
        assert r["domain"] == "political" and r["evidence_class"] == "neither"
        assert r["as_of_utc"] == expected[key]["as_of_utc"]
        assert set(expected[key]["evidence_ids"]) == facts[key].keys()
        marker = "The crowd probability for Yes is "
        message = r["messages"][-1]
        assert message["role"] == "user" and message["content"].count(marker) == 1
        block = "Additional dated evidence:\n" + "\n".join("- " + fact for fact in dict.fromkeys(facts[key].values()))
        message["content"] = message["content"].replace(marker, block + "\n\n" + marker)
        r["evidence_class"] = "hard_numbers"
    output = OUT / "train.jsonl.gz"
    data = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in training).encode()
    with output.open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb",mtime=0) as stream:
        stream.write(data)
    with gzip.open(output, "rt", encoding="utf-8") as stream:
        actual = list(map(json.loads, stream))
    with gzip.open(frozen, "rt", encoding="utf-8") as stream:
        original = [r for r in map(json.loads,stream) if r["split"]=="train"]
    changed = []
    for a,b in zip(original,actual,strict=True):
        key = a["checkpoint_id"]
        if a == b:
            continue
        assert {k for k in a.keys() | b.keys() if a.get(k)!=b.get(k)} == {"messages","evidence_class"}
        assert a["messages"][:-1] == b["messages"][:-1]
        assert a["messages"][-1]["content"] != b["messages"][-1]["content"]
        changed.append(key)
    assert set(changed) == set(expected)
    report = dict(training_records=len(actual), changed_prompt_count=len(changed),
                  identical_records=len(actual)-len(changed), frozen_sha256=hashlib.sha256(frozen.read_bytes()).hexdigest(),
                  output_sha256=hashlib.sha256(output.read_bytes()).hexdigest(), changed_ids=sorted(changed))
    (OUT/"verification.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")

if __name__ == "__main__":
    build()
