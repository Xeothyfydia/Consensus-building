"""Prepare the checkpoint pilot from pinned Git objects without loading outcomes."""
from collections import Counter
from datetime import datetime, timedelta
import json
import random
import re
import subprocess
from pathlib import Path

DATA = "8fc635e178713f2682e07ac15738cb3175f3677e"
FACTS = "11f328bf124850670f0d25873a75cc3699cd5c3c"
BASELINES = "2cd2be8c75bed6194473cef077979456d80928c7"
OLD = "10269e7735b681fabf20188349ae2e946a35fec3"
MC = "training_data/multi_checkpoint_v1/full/"
CP = "experiments/crowd_mistakes/checkpoints/"
STEP = "experiments/multi_checkpoint_step2/"
R2 = STEP + "hard_numbers_round2/"
MONTHS = "January February March April May June July August September October November December"
DATE = re.compile(
    r"\b20\d\d-\d{2}-\d{2}\b|\b(?:" + "|".join(MONTHS.split())
    + r"|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.?\s+\d{1,2}(?:,?\s+20\d{2})?",
    re.I,
)
CALENDAR = re.compile(
    DATE.pattern + r"|\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b"
    r"|\b(?:end[- ]of[- ])?(?:" + "|".join(MONTHS.lower().split())
    + r")\b|\b20\d{2}\b|\bQ[1-4]\b", re.I,
)


def blob(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], text=True, encoding="utf-8")


def lines(raw):
    return [json.loads(line) for line in raw.splitlines() if line.strip()]


def iso(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def later_date(text, cutoff):
    for match in DATE.finditer(text):
        value = match.group().replace(".", "").replace(",", "")
        for fmt in ("%Y-%m-%d", "%B %d %Y", "%b %d %Y", "%B %d", "%b %d"):
            try:
                found = datetime.strptime(value, fmt).date()
            except ValueError:
                continue
            if found.year == 1900:
                found = found.replace(year=cutoff.year)
            if found > cutoff:
                return True
            break
    return False


def evidence(record, checkpoint):
    cutoff = iso(checkpoint["as_of_utc"]).date()
    hard = "hard_numbers" in record
    facts = record["hard_numbers"]["data_points"] if hard else record["state_facts"]["facts"]
    for fact in facts:
        published = fact.get("published", "")
        try:
            day = iso(published).date()
        except (ValueError, AttributeError):
            continue
        # Daily evidence at the midnight checkpoint needs explicit proof of precedence.
        earlier = re.search(r"before (?:the )?(?:checkpoint|cutoff)", fact.get("note", ""), re.I)
        if day > cutoff or (day == cutoff and not earlier):
            continue
        if later_date(json.dumps(fact, ensure_ascii=False), cutoff):
            continue
        name = fact.get("series") if hard else fact.get("fact")
        value = fact.get("value")
        if name and value is not None:
            yield f"{published}: {CALENDAR.sub('[date]', str(name))} — {CALENDAR.sub('[date]', str(value))} {fact.get('unit', '')}".strip()


def candidates():
    checkpoints = {r["checkpoint_id"]: r for r in lines(blob(DATA, MC + "checkpoints.jsonl"))
                   if r["split"] in {"train", "validation"}}
    facts, teachers = {}, {}
    key = json.loads(blob(FACTS, CP + "checkpoint_key.json"))
    round2 = {r["id"]: r for r in lines(blob(BASELINES, R2 + "rows.jsonl"))}

    def add(revision, path, mapping, target):
        for row in lines(blob(revision, path)):
            checkpoint = mapping.get(row["id"], {}).get("checkpoint_id")
            if checkpoint in checkpoints:
                target.setdefault(checkpoint, []).append(row)

    add(FACTS, CP + "cp_hard_numbers.jsonl", key, facts)
    add(BASELINES, R2 + "hard_numbers_audited.jsonl", round2, facts)
    add(FACTS, CP + "forecasts/hard_numbers.jsonl", key, teachers)
    for batch in range(1, 13):
        add(BASELINES, R2 + f"forecasts/batch_{batch:02}.jsonl", round2, teachers)
    for group in ("fresh", "mid", "rest", "sib", "third"):
        name = {"fresh": "fresh_", "sib": "sibling_", "third": "third_"}.get(group, "")
        mapping = json.loads(blob(FACTS, CP + name + "checkpoint_key.json"))
        add(FACTS, CP + f"cp_state_facts_{group}.jsonl", mapping, facts)

    good, missing = [], []
    for identifier, row in checkpoints.items():
        records = facts.get(identifier, [])
        safe = [(record, list(evidence(record, row))) for record in records]
        safe = [(record, entries) for record, entries in safe if entries]
        if not safe:
            missing.append(identifier)
            continue
        hard = any("hard_numbers" in record for record, _ in safe)
        choices = [t for t in teachers.get(identifier, []) if hard and
                   t.get("recognised_outcome") is False and isinstance(t.get("probability"), (int, float))
                   and 0 <= t["probability"] <= 1]
        row["facts"] = list(dict.fromkeys(line for record, entries in safe
                                         if not hard or "hard_numbers" in record for line in entries))
        row["hard"] = hard
        row["teacher"] = choices[0] if choices else None
        good.append(row)
    return good, missing


def select(rows):
    rng = random.Random(604)
    rows = sorted(rows, key=lambda row: row["checkpoint_id"])
    rng.shuffle(rows)
    rows.sort(key=lambda row: (not row["hard"], row["teacher"] is None))
    limits = {"train": 150, "validation": 60}
    events, totals = Counter(), Counter()
    selected = []
    for row in rows:
        split, event = row["split"], row["event_key"]
        if totals[split] < limits[split] and events[event] < 2:
            totals[split] += 1
            events[event] += 1
            selected.append(row)
    return sorted(selected, key=lambda row: (row["as_of_utc"], row["checkpoint_id"]))


def save(path, data):
    path = Path(path)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)


def prepare(directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    rows, missing = candidates()
    rows = select(rows)
    save(directory / "pilot_rows.json", rows)
    save(directory / "no_facts.json", sorted(missing))
    return rows


if __name__ == "__main__":
    import sys
    print(Counter(row["split"] for row in prepare(sys.argv[1])))
