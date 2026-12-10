"""Build outcome-blind paired validation arms; argument: expanded training_data directory."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = Path(sys.argv[1])
def rows(path):
    return list(map(json.loads, path.read_text().splitlines()))

teacher = {r["checkpoint_id"]: r["teacher_probability"] for r in rows(ROOT/"training_data/multi_checkpoint_teacher/validation.jsonl")}
updates = {}
for path in (ROOT/"experiments/validation_hard_numbers").rglob("forecasts_*.jsonl"):
    for r in rows(path):
        assert r["checkpoint_id"] not in updates
        updates[r["checkpoint_id"]] = r["probability"]
assert len(updates)==452 and updates.keys() <= teacher.keys()
teacher.update(updates)
previous = {}
out = []
for r in sorted((r for r in rows(DATA/"multi_checkpoint_v1/full/checkpoints.jsonl") if r["split"]=="validation"), key=lambda r:r["as_of_utc"]):
    k,e,c = r["checkpoint_id"],r["event_key"],r["crowd_probability"]
    prior = previous.get(e)
    direction = 0
    if prior and prior[0]<r["crowd_observed_at_utc"]:
        direction = max(-.05,min(.05,.25*(c-prior[1])))
    previous[e] = r["crowd_observed_at_utc"],c
    t = teacher[k]
    capped = max(-.05,min(.05,t-c))
    out.append(dict(id=k,event=e,family=r["family"],domain=r["domain"],crowd=c,teacher=t,
                    momentum=max(0,min(1,c+direction)),capped=c+capped,
                    combined=max(0,min(1,c+max(-.05,min(.05,capped+direction))))))
assert len(out)==len(teacher)==499
(HERE/"predictions.jsonl").write_text("".join(json.dumps(r)+"\n" for r in out))
