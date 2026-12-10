"""Conservative diagnostic: discount only a same-direction, already-observed shift."""
import json
from pathlib import Path
here=Path(__file__).resolve().parent
saved={r["id"]:r for r in map(json.loads,(here.parent/"prophethacks_validation/predictions.jsonl").read_text().splitlines())}
out=[]
for p in map(json.loads,(here/"pairs.jsonl").read_text().splitlines()):
    r=saved[p["id"]]
    shift=r["teacher"]-r["crowd"]
    move=p["after"][1]-p["before"][1]
    discount=min(abs(move),abs(shift)) if move*shift>0 else 0
    adjusted=r["teacher"]-(discount if shift>0 else -discount)
    out.append(dict(id=r["id"],crowd=r["crowd"],teacher=r["teacher"],adjusted=adjusted))
(here/"cpu_predictions.jsonl").write_text("".join(json.dumps(r)+"\n" for r in out))
