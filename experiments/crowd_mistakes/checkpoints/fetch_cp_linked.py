"""Item 2 for the checkpoint rows: same as fetch_linked_markets.py, priced at each checkpoint's crowd time.

Other-venue matches: validation/test events reuse the matches made for the 250-question test (data/linked_matches,
keyed by z-id); train events use matches made for this check (MATCH_DIR, keyed by e-id, see
train_event_match_ids.json). Markets created after a checkpoint simply have no price there and are dropped.
Usage: python -X utf8 checkpoints/fetch_cp_linked.py TRAIN_MATCH_DIR OUT_JSONL
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import fetch_linked_markets as F  # noqa: E402
from common import ZS, jl  # noqa: E402

rows = jl(HERE / "checkpoint_rows.jsonl")
key = json.loads((ZS / "forecasts" / "key.json").read_text(encoding="utf-8"))
z_by_event = {v["event_key"]: z for z, v in key.items()}
old = {r["id"]: r for p in sorted((HERE.parent / "data" / "linked_matches").glob("batch_*.jsonl")) for r in jl(p)}
e_ids = json.loads((HERE / "train_event_match_ids.json").read_text(encoding="utf-8"))
new = {e_ids[r["id"]]: r for p in sorted(Path(sys.argv[1]).glob("batch_*.jsonl")) for r in jl(p)}
matches = {}
for r in rows:
    m = new.get(r["event_key"]) if r["split"] == "train" else old.get(z_by_event.get(r["event_key"]))
    if m:
        matches[r["id"]] = m
print(len(rows), "rows,", len(matches), "with a match record")
with ThreadPoolExecutor(8) as ex:
    out = list(ex.map(lambda r: F.one(r["id"], r, matches), rows))
with open(sys.argv[2], "w", encoding="utf-8") as h:
    for r in out:
        h.write(json.dumps(r, ensure_ascii=False) + "\n")
