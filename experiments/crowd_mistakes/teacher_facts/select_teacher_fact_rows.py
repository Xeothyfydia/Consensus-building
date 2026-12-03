"""Rows for gathering state facts and hard numbers on the teacher's questions (user chose this Dec 3 2026, after state
facts passed the third and fourth fresh checks): all 500 train and 100 validation questions of
training_data/simple_forecasting_v1/verification. Test is left untouched.

Cutoff per row = the crowd observation time (input.crowd_observed_at_utc), the same rule as the checkpoint sets; the
leak filter keeps a fact only if published before that day. Ids: qt### (train) and qv### (validation), ordered by
family and cutoff so related questions are gathered together. No labels are written.
Outputs: teacher_fact_rows.jsonl and chunk_k.txt (gathering lists of about 150 rows, split at family boundaries).
Usage: python -X utf8 experiments/crowd_mistakes/teacher_facts/select_teacher_fact_rows.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "training_data" / "simple_forecasting_v1" / "verification"
rows = []
for split, pre in (("train", "qt"), ("validation", "qv")):
    src = [json.loads(l) for l in (DATA / f"{split}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    src.sort(key=lambda r: (r["family"], r["input"]["crowd_observed_at_utc"], r["event_key"]))
    for k, r in enumerate(src, 1):
        e = r["input"]
        rows.append({"id": f"{pre}{k:03d}", "split": split, "event_key": r["event_key"], "family": r["family"],
                     "forecast_as_of_utc": e["forecast_as_of_utc"], "crowd_observed_at_utc": e["crowd_observed_at_utc"],
                     "crowd_probability": r["crowd_probability"], "question": e["question"].strip()})
with open(HERE / "teacher_fact_rows.jsonl", "w", encoding="utf-8") as f:
    for r in rows:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
chunks, cur = [], []
for i, r in enumerate(rows):
    cur.append(r)
    nxt = rows[i + 1] if i + 1 < len(rows) else None
    if nxt is None or (len(cur) >= 150 and nxt["family"] != r["family"]) or len(cur) >= 175:
        chunks.append(cur)
        cur = []
for k, ch in enumerate(chunks, 1):
    (HERE / f"chunk_{k}.txt").write_text("".join(
        f"{r['id']} | {r['crowd_observed_at_utc'][:16]} | {' '.join(r['question'].split())}\n" for r in ch), encoding="utf-8")
print(len(rows), "rows;", [len(c) for c in chunks], "per chunk")
