"""Test 3: mispricing prompt. Same 250 questions and long (~2,000-token) backgrounds as test 1, re-batched so
that no forecaster sees two rows from the same topic group with different forecast dates.

Each topic group's distinct forecast dates are spread over different batches (date i of a group goes to batch
(i + offset) mod N), so a later-dated row can never be read alongside an earlier related one. Rows from groups with
a single date fill batches to keep them balanced. Ids are the same opaque ids as before.

Usage: python -X utf8 build_mispricing_batches.py LONG_BACKGROUND_DIR KEY_JSON OUT_DIR
"""
import json
import re
import sys
from pathlib import Path

N_BATCHES = 10


def topic_group(f):
    g = re.sub(r"(-week-ending)?-\d{4}(-\d{2}){0,2}$", "", f)
    g = re.sub(r"-(nov|oct|sep|aug|jul|jun|may)-\d+(-\d+)?$", "", g)
    if g.startswith("us-aaa-national"):
        return "us-aaa-fuel"
    return "iran" if "iran" in g else g


src, key_path, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
items = [json.loads(x) for p in sorted(src.glob("batch_*.jsonl")) for x in p.read_text(encoding="utf-8").splitlines()]
key = json.loads(key_path.read_text(encoding="utf-8"))
groups = {}
for it in items:
    g = topic_group(key[it["id"]]["family"])
    groups.setdefault(g, {}).setdefault(it["forecast_as_of_utc"][:10], []).append(it)
batches = [[] for _ in range(N_BATCHES)]
multi = sorted((g for g in groups if len(groups[g]) > 1), key=lambda g: -sum(len(v) for v in groups[g].values()))
for gi, g in enumerate(multi):
    sizes = [len(b) for b in batches]
    offset = min(range(N_BATCHES), key=lambda o: sum(sizes[(i + o) % N_BATCHES] for i in range(len(groups[g]))))
    for i, d in enumerate(sorted(groups[g])):
        batches[(i + offset) % N_BATCHES].extend(groups[g][d])
for g in sorted(g for g in groups if len(groups[g]) == 1):
    rows = next(iter(groups[g].values()))
    min(batches, key=len).extend(rows)
# verify: within a batch, each group has at most one forecast date
for b in batches:
    seen = {}
    for it in b:
        g = topic_group(key[it["id"]]["family"])
        assert seen.setdefault(g, it["forecast_as_of_utc"][:10]) == it["forecast_as_of_utc"][:10]
out.mkdir(parents=True, exist_ok=True)
for i, b in enumerate(batches, 1):
    b.sort(key=lambda it: it["id"])
    (out / f"batch_{i:02d}.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in b), encoding="utf-8")
print({"batches": [len(b) for b in batches], "rows": sum(len(b) for b in batches)})
