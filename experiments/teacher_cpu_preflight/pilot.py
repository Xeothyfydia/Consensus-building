"""Freeze a proportional validation pilot without loading outcomes."""
import gzip
import hashlib
import json
from collections import defaultdict
from pathlib import Path

root = Path(__file__).resolve().parent
groups = defaultdict(list)
for row in map(json.loads, gzip.open(root/"inputs.jsonl.gz", "rt")):
    if row["split"] == "validation":
        groups[row["domain"],row["evidence_class"]].append(row["checkpoint_id"])
total = sum(map(len, groups.values()))
quota = {k: 64 * len(v) / total for k,v in groups.items()}
counts = {k:int(v) for k,v in quota.items()}
for k in sorted(groups, key=lambda k: counts[k]-quota[k])[:64-sum(counts.values())]:
    counts[k] += 1
ids = [i for k in sorted(groups) for i in sorted(groups[k],key=lambda i:hashlib.sha256(("42/"+i).encode()).digest())[:counts[k]]]
(root/"pilot_ids.json").write_text(json.dumps(ids,indent=2)+"\n")
