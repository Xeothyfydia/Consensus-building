"""Match approved observed series to numeric checkpoint thresholds."""
from collections import Counter, defaultdict
from datetime import date
import json
import math
import re

from pilot import BASELINES, CP, DATA, FACTS, MC, R2, STEP, blob, iso, later_date, lines, save

NUMBER = r"(-?[\d,]+(?:\.\d+)?)"
METRICS = {
    "payrolls": (rf"Will above {NUMBER} jobs be added", r"Nonfarm payrolls monthly change \(latest\)",
                 "jobs", 100_000),
    "unemployment": (rf"Will the unemployment rate \(U-3\) be above {NUMBER}%",
                     r"Unemployment rate U-3 \(latest\)", "%", 1),
    "headline_cpi": (rf"Will CPI rise more than {NUMBER}%",
                     r"Headline CPI-U \(CPIAUCSL\) m/m SA, latest(?: \(.*\))?", "%", .5),
    "core_cpi": (rf"Will CPI Core rise more than {NUMBER}%",
                 r"Core CPI \(CPILFESL\) m/m SA, latest(?: \(.*\))?|Core CPI m/m \(latest\)", "%", .5),
    "gasoline": (rf"Will average \*\*gas prices\*\* be above [$]{NUMBER}",
                 r"AAA US national average regular gasoline|AAA national average regular gasoline",
                 "USD/gal", 1),
}


def hard_numbers(checkpoints):
    sources = [(FACTS, CP + "cp_hard_numbers.jsonl",
                json.loads(blob(FACTS, CP + "checkpoint_key.json")))]
    for root in (R2, STEP + "hard_numbers_round3/"):
        key = {row["id"]: row for row in lines(blob(BASELINES, root + "rows.jsonl"))}
        sources.append((BASELINES, root + "hard_numbers_audited.jsonl", key))
    facts = defaultdict(list)
    for revision, path, key in sources:
        for record in lines(blob(revision, path)):
            checkpoint = key.get(record["id"], {}).get("checkpoint_id")
            if checkpoint in checkpoints:
                facts[checkpoint].extend(record["hard_numbers"]["data_points"])
    return facts


def eligible(fact, cutoff, series, unit):
    value = fact.get("value")
    if (type(value) not in (int, float) or not math.isfinite(value)
            or fact.get("unit") != unit or not re.fullmatch(series, fact.get("series", ""), re.I)):
        return False
    try:
        observed = date.fromisoformat(fact["observed"])
        published = date.fromisoformat(fact["published"])
    except (KeyError, TypeError, ValueError):
        return False
    return observed <= published < cutoff and not later_date(json.dumps(fact), cutoff)


def prepare_numeric(output):
    checkpoints = {row["checkpoint_id"]: row for row in lines(blob(DATA, MC + "checkpoints.jsonl"))
                   if row["split"] in {"train", "validation"}}
    records = hard_numbers(checkpoints)
    previous = defaultdict(dict)
    result = []
    print("Matching dated releases to supported threshold contracts…", flush=True)
    for row in sorted(checkpoints.values(), key=lambda row: (row["as_of_utc"], row["checkpoint_id"])):
        if not row["event_key"].startswith("kalshi:"):
            continue
        question = row["input"].splitlines()[0].removeprefix("Question: ")
        for metric, (pattern, series, unit, scale) in METRICS.items():
            match = re.match(pattern, question, re.I)
            if not match:
                continue
            threshold = float(match.group(1).replace(",", ""))
            cutoff = iso(row["as_of_utc"]).date()
            current = [fact for fact in records[row["checkpoint_id"]] if eligible(fact, cutoff, series, unit)]
            history = previous[row["event_key"]]
            for fact in sorted(current, key=lambda fact: (fact["observed"], fact["published"])):
                history.setdefault(fact["observed"], fact)
            latest, prior = (sorted(history.values(), key=lambda fact: fact["observed"], reverse=True)
                             + [None, None])[:2]
            features = None
            if latest:
                distance = (latest["value"] - threshold) / scale
                trend = (latest["value"] - prior["value"]) / scale if prior else 0.0
                features = [max(-4, min(4, value)) for value in (distance, trend)]
            columns = ("checkpoint_id", "event_key", "family", "domain", "split", "position",
                       "as_of_utc", "crowd_probability")
            result.append({**{key: row[key] for key in columns}, "metric": metric,
                           "threshold": threshold, "unit": unit, "features": features,
                           "latest": latest, "previous": prior})
            break
    save(output / "numeric_features.json", result)
    print("Supported rows:", dict(Counter(row["split"] for row in result)), flush=True)
    print("Rows with a reading:", dict(Counter(row["split"] for row in result if row["features"])), flush=True)
    return result
