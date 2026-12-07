"""Build blinded packets from the pinned checkpoint dataset and dated supplemental evidence."""
import argparse
import json
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent

def read(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]

def write(path, rows):
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")

def utc(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)

def build(data, extra):
    meta = {r["id"]: r["checkpoint_id"] for r in read(EXP / "meta.jsonl")}
    known = {meta[r["id"]]:r for r in read(EXP / "inputs.jsonl")}
    history = defaultdict(list)
    for k, row in known.items():
        history[k.rsplit("@", 1)[0]].append(row)
    timeline = {r["entry_id"]: r for r in read(data / "full/timelines.jsonl")}
    packets = {}
    for cp in read(data / "full/checkpoints.jsonl"):
        key = cp["checkpoint_id"]
        quote = utc(cp["crowd_observed_at_utc"])
        at = utc(cp["as_of_utc"])
        prefix = cp["input"].split("Timeline (oldest first):")[0].strip()
        entries = [timeline[i] for i in cp["visible_entry_ids"] if utc(timeline[i]["public_at_utc"]) < quote]
        timeline_text = [f"- {e['public_at_utc'][:10]}: {e['text']}" for e in entries]
        points = []
        eligible = [r for r in history[cp["event_key"]] if utc(r["forecast_as_of_utc"]) <= at]
        if eligible:
            previous = max(eligible, key=lambda r: r["forecast_as_of_utc"])
            for p in previous["hard_numbers"]["data_points"]:
                # Treat a date-only publication as available after the end of that UTC day.
                published = p["published"]
                end = utc(published[:10] + "T00:00:00Z") + timedelta(days=1)
                if end < quote:
                    points.append(p)
        visible_text = {" ".join(e["text"].casefold().split()) for e in entries}
        for e in cp.get("evidence", []) + extra.get(key, []):
            posted = utc(e["published_at_utc"])
            if posted >= quote or posted + timedelta(days=1) > at:
                continue
            if e["kind"] == "hard_number":
                if " ".join(e["text"].casefold().split()) in visible_text or e.get("already_in_control") or e.get("duplicate_of_common_timeline"):
                    continue
                points.append(dict(series=e["text"], source=e["source_url"], published=e["published_at_utc"],
                                   value="", unit="", observed=e.get("observed", ""), note=""))
            else:
                timeline_text.append(f"- {e['published_at_utc'][:10]}: {e['text']}")
        points = list({json.dumps(x, sort_keys=True): x for x in points}.values())
        crowd = cp['crowd_probability']
        packets[key] = dict(id=key, input=prefix+"\n\nTimeline (oldest first):\n"+"\n".join(timeline_text)+
                            f"\n\nAs of {at.date()}, the crowd probability is {crowd:.3f}.",
                            crowd_probability_yes=crowd, forecast_as_of_utc=cp["as_of_utc"],
                            crowd_observed_at_utc=cp["crowd_observed_at_utc"], hard_numbers={"data_points":points})
    return packets

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("dataset", type=Path)
    ap.add_argument("--teacher-packets", type=Path)
    args = ap.parse_args()
    extra = defaultdict(list)
    src = HERE / "political_evidence.jsonl"
    if src.exists():
        for row in read(src):
            extra[row["checkpoint_id"]].extend(row["evidence"])
    packets = build(args.dataset, extra)
    write(HERE / "inputs.jsonl", (packets[r["checkpoint_id"]] for r in read(HERE/"manifest.jsonl")))
    if args.teacher_packets:
        write(args.teacher_packets, packets.values())
