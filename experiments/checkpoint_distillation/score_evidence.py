"""Fit a fixed regularized crowd offset to frozen, outcome-blind ratings."""
from collections import Counter

import numpy as np
from scipy.optimize import minimize_scalar

from pilot import save
from score import FRESH_EXPECTED, FRESH_MINIMUM, calibrate, forecast_digest, load, report, sigmoid

DIRECTION = {"raise": 1, "lower": -1, "hold": 0}
REFERENCES = ("crowd", "platt", "horizon_platt", "phi_direct")


def fit_offset(rows):
    counts = Counter(row["event_key"] for row in rows)
    weights = np.array([1 / counts[row["event_key"]] for row in rows])
    crowd = np.array([row["logit"] for row in rows])
    direction = np.array([row["direction"] for row in rows])
    outcomes = np.array([row["y"] for row in rows])

    def loss(beta):
        logits = crowd + beta * direction
        return np.average(np.logaddexp(0, logits) - outcomes * logits, weights=weights) + .05 * beta**2

    fit = minimize_scalar(loss, bounds=(0, 2), method="bounded")
    if not fit.success:
        raise RuntimeError(fit.message)
    return float(fit.x) if loss(fit.x) < loss(0) else 0.0


def score_evidence(directory, ratings, phi_direct, model):
    rows = load(directory, phi_direct)
    if set(ratings) != {row["checkpoint_id"] for row in rows} or set(phi_direct) != set(ratings):
        raise ValueError("Ratings and direct forecasts must match all pilot checkpoints.")
    train = [row for row in rows if row["split"] == "train"]
    validation = [row for row in rows if row["split"] == "validation"]
    coverage = {}
    for split, group in (("train", train), ("validation", validation)):
        for row in group:
            rating = ratings[row["checkpoint_id"]]
            row["direction"] = DIRECTION[rating["direction"]] if rating else 0
            row["phi_direct"] = row["teacher"]
        valid = sum(ratings[row["checkpoint_id"]] is not None for row in group)
        rated = sum((ratings[row["checkpoint_id"]] or {}).get("source") == "phi" for row in group)
        coverage[split] = {"total": len(group), "valid": valid, "rated_by_phi": rated,
                           "moves": sum(row["direction"] != 0 for row in group),
                           "direction_counts": {name: sum(row["direction"] == sign for row in group)
                                                for name, sign in DIRECTION.items()}}
    print("Fitting family-held-out train offsets and the train-only validation offset…", flush=True)
    beta = fit_offset(train)
    counts = Counter(row["event_key"] for row in train)
    # Derivative at zero of event-weighted unpenalized log loss.
    slope = sum(row["direction"] * (sigmoid(row["logit"]) - row["y"]) / counts[row["event_key"]]
                for row in train) / len(counts)
    by_family = {family: fit_offset([row for row in train if row["family"] != family])
                 for family in sorted({row["family"] for row in train})}
    for row in rows:
        weight = by_family[row["family"]] if row["split"] == "train" else beta
        row["evidence"] = (sigmoid(row["logit"] + weight * row["direction"])
                           if row["direction"] and weight else row["crowd"])
    calibrate(rows)
    reports = {split: report(group, ("evidence",), REFERENCES)["evidence"]
               for split, group in (("train", train), ("validation", validation))}
    adequate = all(coverage[split]["total"] == expected
                   and coverage[split]["valid"] >= FRESH_MINIMUM[split]
                   for split, expected in FRESH_EXPECTED.items())
    comparison = reports["validation"]
    promising = (all(comparison[ref]["event_weighted"]["delta"] < 0 for ref in REFERENCES)
                 and comparison["crowd"]["family_weighted"]["delta"] < 0)
    forecasts = {row["checkpoint_id"]: {"probability": row["evidence"]} for row in rows}
    result = {
        "status": "inconclusive_coverage" if not adequate else ("promising" if promising else "failed"),
        "teacher_model": model, "coverage": coverage, "reports": reports, "beta": beta,
        "forecast_digest": forecast_digest(forecasts), "ratings_digest": forecast_digest(ratings),
        "evaluation": "exploratory_reused_validation", "train_loss_slope_at_zero": slope,
    }
    save(directory / "evidence_forecasts.json", forecasts)
    save(directory / "evidence_scores.json", result)
    return result
