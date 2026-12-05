"""Score numerical features with leave-one-family-out train predictions."""
from collections import Counter
import json

import numpy as np
from scipy.optimize import minimize

from pilot import BASELINES, STEP, blob, iso, save
from score import calibrate, logit, outcome_map, report, sigmoid


def fit_offset(train):
    covered = [row for row in train if row["features"] is not None]
    if not covered:
        return np.zeros(2)
    counts = Counter(row["event_key"] for row in covered)
    weights = np.array([1 / counts[row["event_key"]] for row in covered])
    features = np.array([row["features"] for row in covered])
    outcomes = np.array([row["y"] for row in covered])
    offsets = np.array([row["logit"] for row in covered])

    def objective(beta):
        logits = offsets + features @ beta
        return np.average(np.logaddexp(0, logits) - outcomes * logits, weights=weights) + .05 * (beta @ beta)

    fitted = minimize(objective, np.zeros(2), method="L-BFGS-B", bounds=[(0, 2)] * 2)
    if not fitted.success:
        raise RuntimeError(fitted.message)
    return fitted.x


def score_numeric(output):
    rows = json.loads((output / "numeric_features.json").read_text())
    outcomes = outcome_map()
    deadlines = json.loads(blob(BASELINES, STEP + "deadlines.json"))
    for row in rows:
        row["y"] = outcomes[row["event_key"]]
        row["crowd"] = row["crowd_probability"]
        row["logit"] = logit(row["crowd"])
        end = iso(deadlines[row["event_key"]]["deadline"] + "T00:00:00+00:00")
        row["horizon"] = np.log1p(max(0, (end - iso(row["as_of_utc"])).total_seconds() / 86400))
    train = [row for row in rows if row["split"] == "train"]
    validation = [row for row in rows if row["split"] == "validation"]
    families = sorted({row["family"] for row in train})
    for index, family in enumerate(families, 1):
        beta = fit_offset([row for row in train if row["family"] != family])
        target = [row for row in train if row["family"] == family]
        predict(target, beta)
        print(f"Scored train family {index}/{len(families)}: {family}", flush=True)
    beta = fit_offset(train)
    predict(validation, beta)
    print("Fitting crowd calibration baselines…", flush=True)
    calibrate(rows)
    references = ("crowd", "platt", "horizon_platt")
    result = {
        "status": "exploratory_no_validation" if not validation else "exploratory_reused_splits",
        "full_train_coefficients": beta.tolist(),
        "coverage": {name: {
            "rows": len(group), "families": len({row["family"] for row in group}),
            "distance": sum(row["latest"] is not None for row in group),
            "trend": sum(row["previous"] is not None for row in group),
        } for name, group in (("train", train), ("validation", validation))},
        "train": report(train, ("numeric",), references)["numeric"],
        "validation": report(validation, ("numeric",), references)["numeric"] if validation else None,
    }
    save(output / "numeric_scores.json", result)
    return result


def predict(rows, beta):
    for row in rows:
        shift = float(beta @ row["features"]) if row["features"] is not None else 0.0
        row["numeric"] = sigmoid(row["logit"] + shift) if shift else row["crowd"]
