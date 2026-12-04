"""Only this module reads outcome sources. Score frozen pilot predictions."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from sklearn.linear_model import LogisticRegression

from pilot import BASELINES, DATA, STEP, blob, iso, save

ARMS = ("teacher", "halfway_10_90", "platt", "horizon_platt")
REVIEWS = "training_data/simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json"


def outcome_map():
    return {row["event_key"]: int(row["label"]) for row in json.loads(blob(DATA, REVIEWS))
            if row.get("label") in (0, 1, "0", "1")}


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return float(np.log(p / (1 - p)))


def sigmoid(x):
    return float(1 / (1 + np.exp(-x)))


def load(directory, fresh=None):
    rows = json.loads((directory / "pilot_rows.json").read_text())
    outcomes = outcome_map()
    deadlines = json.loads(blob(BASELINES, STEP + "deadlines.json"))
    for row in rows:
        event = row["event_key"]
        row["y"] = outcomes[event]
        row["crowd"] = row["crowd_probability"]
        row["logit"] = logit(row["crowd"])
        end = iso(deadlines[event]["deadline"] + "T00:00:00+00:00")
        row["horizon"] = np.log1p(max(0, (end - iso(row["as_of_utc"])).total_seconds() / 86400))
        if fresh is not None:
            row["teacher"] = fresh.get(row["checkpoint_id"])
        teacher = row["teacher"]["probability"] if row["teacher"] else row["crowd"]
        row["teacher"] = teacher
        row["halfway_10_90"] = (
            sigmoid((row["logit"] + logit(teacher)) / 2)
            if 0.1 <= row["crowd"] <= 0.9 else row["crowd"]
        )
    return rows


def calibrate(rows):
    train = [row for row in rows if row["split"] == "train"]
    for arm, fields in (("platt", ("logit",)), ("horizon_platt", ("logit", "horizon"))):
        for family in sorted({row["family"] for row in rows}):
            fit = [row for row in train if row["family"] != family]
            target = [row for row in rows if row["family"] == family]
            if target[0]["split"] == "validation":
                fit = train
            counts = Counter(row["event_key"] for row in fit)
            events = defaultdict(set)
            for row in fit:
                events[row["family"]].add(row["event_key"])
            weight = np.array([1 / counts[row["event_key"]] / np.sqrt(len(events[row["family"]]))
                               for row in fit])
            x = lambda group: [[row[field] for field in fields] for row in group]
            model = LogisticRegression(C=1, max_iter=1000)
            model.fit(x(fit), [row["y"] for row in fit], sample_weight=weight / weight.mean())
            for row, p in zip(target, model.predict_proba(x(target))[:, 1]):
                row[arm] = float(p)


def paired(rows, arm, reference, weight_by=None):
    if not rows:
        return None
    groups = defaultdict(list)
    counts = Counter(row[weight_by] for row in rows) if weight_by else None
    for row in rows:
        weight = 1 / counts[row[weight_by]] if counts else 1
        groups[row["family"]].append((weight, (row[arm] - row["y"]) ** 2,
                                     (row[reference] - row["y"]) ** 2))
    totals = np.array([(z[:, 0].sum(), z[:, 0] @ z[:, 1], z[:, 0] @ z[:, 2])
                       for values in groups.values() for z in [np.array(values)]])
    weight, a, b = totals.sum(axis=0)
    rng = np.random.default_rng(604)
    samples = totals[rng.integers(len(totals), size=(4000, len(totals)))].sum(axis=1)
    return {"rows": len(rows), "families": len(groups), "brier": a / weight,
            "reference_brier": b / weight, "delta": (a - b) / weight,
            "ci95": np.quantile((samples[:, 1] - samples[:, 2]) / samples[:, 0], [.025, .975]).tolist()}


def report(rows, arms, references=("crowd", "platt", "horizon_platt", "teacher")):
    slices = {"overall": (rows, None), "event_weighted": (rows, "event_key"),
              "family_weighted": (rows, "family")}
    for field, values in (("domain", ("political", "nonpolitical")), ("position", range(1, 6))):
        for value in values:
            slices[str(value)] = ([row for row in rows if row[field] == value], None)
    return {arm: {reference: {name: paired(group, arm, reference, weight)
                               for name, (group, weight) in slices.items()}
                  for reference in references if reference != arm}
            for arm in arms}


FRESH_MINIMUM = {"train": 135, "validation": 54}
FRESH_EXPECTED = {"train": 150, "validation": 60}


def forecast_digest(forecasts):
    return hashlib.sha256(json.dumps(forecasts, sort_keys=True).encode()).hexdigest()


def gate(directory, fresh=None, previous_teacher=None, teacher_model=None, qwen25_teacher=None):
    rows = load(directory, fresh)
    calibrate(rows)
    coverage = {row["checkpoint_id"]: row["teacher"] is not None
                for row in json.loads((directory / "pilot_rows.json").read_text())}
    if fresh is not None:
        coverage = {identifier: fresh.get(identifier) is not None for identifier in coverage}
    splits = ("train", "validation")
    totals = Counter(row["split"] for row in rows)
    valid = Counter(row["split"] for row in rows if coverage[row["checkpoint_id"]])
    adequate = fresh is None or (totals == FRESH_EXPECTED and all(
        valid[split] >= FRESH_MINIMUM[split] for split in splits
    ))
    covered = [row for row in rows if row["split"] == "train" and coverage[row["checkpoint_id"]]]
    candidates = {
        arm: {ref: paired(covered, arm, ref, "event_key") for ref in ("crowd", "platt", "horizon_platt")}
        for arm in ("teacher", "halfway_10_90")
    }
    passing = [arm for arm, comparisons in candidates.items()
               if adequate and all(result and result["delta"] < 0 for result in comparisons.values())]
    result = {"passing": passing, "gate": candidates,
              "reports": {split: report([row for row in rows if row["split"] == split], ARMS)
                          for split in ("train", "validation")},
              "covered_train": report(covered, ARMS)}
    if fresh is not None:
        result.update(
            status="inconclusive_coverage" if not adequate else ("passed" if passing else "failed"),
            coverage={split: {"total": totals[split], "valid": valid[split],
                              "minimum": FRESH_MINIMUM[split]} for split in splits},
            forecast_digest=forecast_digest(fresh),
        )
    if teacher_model:
        result["teacher_model"] = teacher_model
    for name, reference in (("qwen3_4b", previous_teacher), ("qwen25_7b", qwen25_teacher)):
        if reference is None:
            continue
        if set(reference) != {row["checkpoint_id"] for row in rows} or any(
            value is None for value in reference.values()
        ):
            raise ValueError(f"Expected a complete forecast set for {name}.")
        for row in rows:
            row[name] = reference[row["checkpoint_id"]]["probability"]
        result[f"vs_{name}"] = {
            split: report([row for row in rows if row["split"] == split],
                          ("teacher",), (name,))["teacher"][name]
            for split in splits
        }
    save(directory / ("teacher_scores.json" if fresh is None else "fresh_teacher_scores.json"), result)
    return result


if __name__ == "__main__":
    print(json.dumps(gate(Path(sys.argv[1]))["gate"], indent=2))


def training_targets(rows):
    outcomes = outcome_map()
    return {row["checkpoint_id"]: outcomes[row["event_key"]] for row in rows if row["split"] == "train"}


def compare_students(directory, fresh):
    rows = load(directory, fresh)
    calibrate(rows)
    validation = [row for row in rows if row["split"] == "validation"]
    arms = ("imitation", "probe", "probability_only", "outcome_filtered", "per_fact", "direct_outcome")
    selections = {}
    results = {"teacher": report(validation, ("teacher",))["teacher"]}
    for arm in arms:
        paths = [directory / f"{arm}.json"] if arm in {"probe", "per_fact"} else [
            directory / f"{arm}_epoch{epoch}.json" for epoch in (1, 2)]
        for path in paths:
            predictions = json.loads(path.read_text())
            for row in validation:
                row[path.stem] = predictions[row["checkpoint_id"]]
        winner = min(paths, key=lambda path: paired(validation, path.stem, "crowd")["brier"]).stem
        selections[arm] = winner
        results[arm] = {path.stem: report(validation, (path.stem,))[path.stem] for path in paths}
    eligible = [arm for arm, winner in selections.items()
                if paired(validation, winner, "crowd", "family")["delta"] < 0
                and paired(validation, winner, "teacher")["delta"] < 0]
    result = {"selection": selections, "eligible": eligible, "validation": results}
    save(directory / "student_scores.json", result)
    return result
