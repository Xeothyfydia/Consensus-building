"""Resume the full teacher inference run using the pilot's pinned model and parser."""
import fcntl
import gzip
import hashlib
import json
import sys
from pathlib import Path

from h100_pilot import HERE, REV, main, pilot_rows


def read_split(filename, split, expected):
    with gzip.open(HERE / filename, "rt") as stream:
        rows = [row for row in map(json.loads, stream) if row["split"] == split]
    assert len({r["checkpoint_id"] for r in rows}) == len(rows) == expected
    assert all([m["role"] for m in r["messages"]] == ["system", "user"] for r in rows)
    return rows


def run(output, pilot):
    train = read_split("training_quality/train.jsonl.gz", "train", 2071)
    validation = read_split("inputs.jsonl.gz", "validation", 499)
    rows = validation + train
    by_id = {row["checkpoint_id"]: row for row in rows}
    assert len(by_id) == len(rows)
    output.mkdir(parents=True, exist_ok=True)
    with (output / ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        fingerprint = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
        manifest = output / "input.sha256"
        if manifest.exists():
            assert manifest.read_text().strip() == fingerprint, "Input release changed"
        else:
            manifest.write_text(fingerprint + "\n")
        for row in pilot_rows():
            key = row["checkpoint_id"]
            assert row == by_id[key]
            name = hashlib.sha256(key.encode()).hexdigest() + ".json"
            source = pilot / name
            if source.exists() and not (output / name).exists():
                raw = source.read_bytes()
                record = json.loads(raw)
                assert record["checkpoint_id"] == key and record["revision"] == REV
                tmp = output / (name + ".tmp")
                tmp.write_bytes(raw)
                tmp.replace(output / name)
        main(output, rows=rows, gpu_memory_utilization=0.80)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
