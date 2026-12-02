"""Shared code for the teacher-rationale experiment.

The teacher and student notebooks import this module so that both use exactly the same
prompt, answer format, parser and scoring. Nothing here reads outcomes except the scoring
functions, which take labels as an explicit argument.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from pathlib import Path

import numpy as np

SPLITS = ("train", "validation", "test")
# v1 (Dec 1): first validation run. v2 (Dec 2): adds the paragraph on stale background vs a live crowd, after
# v1 overrode near-certain crowds from days-old prices (e.g. gas at $4.10 on Nov 5 vs a $4.06 Nov 9 threshold).
# Read at call time, so a notebook can switch with common.PROMPT_VERSION = "v1".
PROMPT_VERSION = "v2"
EXPECTED_ROWS = {"train": 500, "validation": 100, "test": 150}
CLIP = 0.01  # forecasts are clipped to [CLIP, 1 - CLIP] before scoring, crowd included only where it is open

SYSTEM_PROMPT = (
    "You are a careful forecaster. You adjust a prediction market or forecasting community's probability "
    "for a yes/no question. The crowd is usually well calibrated, so you move away from it only for a "
    "concrete reason you can point to in the question, the resolution rules or the background."
)

ANSWER_FORMAT = (
    "End your reply with exactly this format and nothing after it:\n"
    "RATIONALE: <at most 120 words. Name the specific facts or rule details that matter, say whether the crowd "
    "already reflects them, and explain the size and direction of any adjustment>\n"
    "PROBABILITY: <your probability that the question resolves Yes, a decimal between 0 and 1>"
)


def load_splits(data_dir: Path) -> tuple[dict, dict]:
    """Loads train/validation/test, checks sizes and that no family or question crosses splits."""
    splits, sha = {}, {}
    for name in SPLITS:
        raw = (Path(data_dir) / f"{name}.jsonl").read_bytes()
        sha[name] = hashlib.sha256(raw).hexdigest()
        rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
        assert len(rows) == EXPECTED_ROWS[name], f"{name}: expected {EXPECTED_ROWS[name]} rows, found {len(rows)}"
        assert len({r["event_key"] for r in rows}) == len(rows), f"{name}: duplicate questions"
        assert all(r["label"] in (0, 1) and 0 <= r["crowd_probability"] <= 1 for r in rows), f"{name}: bad row"
        splits[name] = rows
    fams = {n: {r["family"] for r in splits[n]} for n in SPLITS}
    keys = {n: {r["event_key"] for r in splits[n]} for n in SPLITS}
    for i, a in enumerate(SPLITS):
        for b in SPLITS[i + 1:]:
            assert not fams[a] & fams[b], f"{a} and {b} share families"
            assert not keys[a] & keys[b], f"{a} and {b} share questions"
    return splits, sha


def strip_label(row: dict) -> dict:
    """The only fields a prompt may use. The outcome is never passed to a prompt builder."""
    return {"event_key": row["event_key"], "family": row["family"], "input": row["input"],
            "crowd_probability": row["crowd_probability"]}


STALE_BACKGROUND_NOTE = (
        "The background is a curated summary and can be days out of date. The crowd is a live price or "
        "community forecast, so it may already reflect news, data releases or price moves that are not in the "
        "background. If the background seems to contradict a confident crowd, the likeliest explanation is that "
        "the crowd knows something newer, not that the crowd is wrong; move against a confident crowd only for a "
        "reason the crowd could not already have priced in.\n\n"
)


def user_prompt(row: dict) -> str:
    event = row["input"]
    as_of = event["forecast_as_of_utc"][:10]
    observed = (event.get("crowd_observed_at_utc") or "")[:10] or "shortly before today"
    source = event.get("crowd_source", "crowd")
    kind = event.get("crowd_probability_kind", "probability")
    crowd = row["crowd_probability"]
    return (
        f"Today is {as_of}. Use only the information below and what was known before today.\n\n"
        f"Question: {event['question']}\n\n"
        f"Resolution rules:\n{event['resolution_criteria']}\n\n"
        f"Background gathered before today:\n{event['event_details']}\n\n"
        f"Crowd forecast: the {source} {kind} was {crowd:.1%} for Yes (observed {observed}).\n\n"
        + (STALE_BACKGROUND_NOTE if PROMPT_VERSION == "v2" else "")
        + "Work out whether the crowd is too high, too low or about right. Check the exact resolution rules "
        "(deadlines, thresholds, tie-breaks), how much time is left and what would have to happen for Yes. "
        "Stay at the crowd's number unless you have a concrete reason to move, and keep any move in proportion "
        "to how strong that reason is.\n\n" + ANSWER_FORMAT
    )


def messages(row: dict) -> list[dict]:
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_prompt(strip_label(row))}]


_PROB = re.compile(r"PROBABILITY:\s*\**\s*([01](?:\.\d+)?|\.\d+)\s*(%?)", re.IGNORECASE)
_PCT = re.compile(r"PROBABILITY:\s*\**\s*(\d{1,3}(?:\.\d+)?)\s*%", re.IGNORECASE)


def split_thinking(text: str) -> tuple[str, str]:
    """Returns (thinking, answer). Text without a closing think tag counts as all answer."""
    if "</think>" in text:
        thinking, answer = text.rsplit("</think>", 1)
        return thinking.replace("<think>", "").strip(), answer.strip()
    return "", text.strip()


def parse_answer(text: str) -> dict:
    """Parses the visible answer. Returns probability (or None), rationale and an error code."""
    thinking, answer = split_thinking(text)
    if "<think>" in text and "</think>" not in text:
        return {"probability": None, "rationale": "", "thinking": text, "error": "unfinished_thinking"}
    probability = None
    pct = list(_PCT.finditer(answer))
    dec = list(_PROB.finditer(answer))
    if pct and (not dec or pct[-1].start() >= dec[-1].start()):
        value = float(pct[-1].group(1)) / 100
        probability = value
    elif dec:
        value = float(dec[-1].group(1))
        probability = value / 100 if dec[-1].group(2) == "%" else value
    if probability is None or not (0 <= probability <= 1):
        return {"probability": None, "rationale": "", "thinking": thinking, "error": "no_probability"}
    match = re.search(r"RATIONALE:\s*(.*?)\s*PROBABILITY:", answer, re.IGNORECASE | re.DOTALL)
    rationale = match.group(1).strip() if match else ""
    if not rationale:
        return {"probability": probability, "rationale": "", "thinking": thinking, "error": "no_rationale"}
    return {"probability": probability, "rationale": rationale, "thinking": thinking, "error": None}


def format_probability(probability: float) -> str:
    return f"{probability:.3f}".rstrip("0").rstrip(".") or "0"


def target_text(rationale: str, probability: float) -> str:
    """The visible answer the student is trained to write. An empty rationale gives the probability-only control."""
    if not rationale.strip():
        return f"PROBABILITY: {format_probability(probability)}"
    return f"RATIONALE: {rationale.strip()}\nPROBABILITY: {format_probability(probability)}"


def pinned_revision(repo: str, before: str):
    """The last Hugging Face revision of `repo` published before the date `before` (YYYY-MM-DD), or None."""
    from huggingface_hub import HfApi
    commits = [c for c in HfApi().list_repo_commits(repo) if c.created_at.date().isoformat() < before]
    if not commits:
        return None
    last = max(commits, key=lambda c: c.created_at)
    return last.commit_id, last.created_at.date().isoformat()


# ---------------------------------------------------------------- scoring

def clip(p):
    return np.clip(np.asarray(p, dtype=float), CLIP, 1 - CLIP)


def logit(p):
    p = np.clip(np.asarray(p, dtype=float), 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def sigmoid(x):
    return 1 / (1 + np.exp(-np.asarray(x, dtype=float)))


def brier(p, y) -> float:
    return float(np.mean((np.asarray(p, dtype=float) - np.asarray(y, dtype=float)) ** 2))


def aggregate(samples: list[float | None], crowd: float) -> tuple[float, int]:
    """Mean of the valid sample probabilities in log-odds space; the crowd if none parsed.

    A settled crowd (0 or 1) is kept as is. Returns (forecast, number of valid samples)."""
    valid = [s for s in samples if s is not None]
    if crowd in (0, 1):
        return float(crowd), len(valid)
    if not valid:
        return float(crowd), 0
    return float(sigmoid(np.mean(logit(clip(valid))))), len(valid)


def halfway(teacher, crowd):
    """Halfway between crowd and teacher in log-odds; no fitted weights."""
    crowd = np.asarray(crowd, dtype=float)
    mixed = sigmoid(0.5 * logit(clip(teacher)) + 0.5 * logit(crowd))
    return np.where((crowd == 0) | (crowd == 1), crowd, mixed)


def halfway_in_band(teacher, crowd, low=0.1, high=0.9):
    """Halfway between crowd and teacher only where the crowd is between low and high; the crowd elsewhere.

    Fixed on Dec 2 2026 after validation, before any train or test scoring: near-certain crowds are usually
    close to resolution and know later data than the background (e.g. a weekly gas price), so the teacher
    should not override them."""
    crowd = np.asarray(crowd, dtype=float)
    band = (crowd >= low) & (crowd <= high)
    return np.where(band, halfway(teacher, crowd), crowd)


def platt(train_crowd, train_y, crowd):
    """Platt scaling of the crowd, fitted on train (same as the scalar-LoRA notebooks)."""
    from sklearn.linear_model import LogisticRegression
    model = LogisticRegression().fit(logit(train_crowd).reshape(-1, 1), train_y)
    return model.predict_proba(logit(crowd).reshape(-1, 1))[:, 1]


def family_weighted(p, y, fam) -> float:
    p, y, fam = map(np.asarray, (p, y, fam))
    return float(np.mean([brier(p[fam == f], y[fam == f]) for f in np.unique(fam)]))


def slices(p, y, fam, domain) -> dict:
    p, y, fam, domain = map(np.asarray, (p, y, fam, domain))
    out = {"overall": brier(p, y), "family_weighted": family_weighted(p, y, fam)}
    for tag in ("political", "nonpolitical"):
        m = domain == tag
        out[tag] = brier(p[m], y[m]) if m.any() else float("nan")
    return out


def family_bootstrap(p, crowd, y, fam, draws=10000, seed=0) -> dict:
    """Paired Brier difference (forecast minus crowd), resampling whole families.

    Negative is better. Returns the mean difference, a 95% interval and the share of resamples
    in which the forecast beats the crowd."""
    p, crowd, y, fam = map(np.asarray, (p, crowd, y, fam))
    diff = (p - y) ** 2 - (crowd - y) ** 2
    groups = [diff[fam == f] for f in np.unique(fam)]
    rng = np.random.default_rng(seed)
    stats = np.array([np.concatenate([groups[i] for i in rng.integers(0, len(groups), len(groups))]).mean()
                      for _ in range(draws)])
    lo, hi = np.percentile(stats, [2.5, 97.5])
    return {"delta": float(diff.mean()), "ci95": [float(lo), float(hi)], "beats_crowd_share": float((stats < 0).mean())}


def direction_stats(p, crowd, y, min_move=0.02) -> dict:
    """On questions where the forecast moved at least min_move from the crowd: how often it moved the
    right way, compared with how often that would happen if the crowd were exactly right."""
    p, crowd, y = map(np.asarray, (p, crowd, y))
    open_q = (crowd > 0) & (crowd < 1)
    up = (p - crowd >= min_move) & open_q
    down = (crowd - p >= min_move) & open_q
    moved = up | down
    if not moved.any():
        return {"moved": 0, "up": 0, "down": 0, "accuracy": None, "crowd_implied": None,
                "mean_abs_move": float(np.abs(p - crowd).mean())}
    correct = np.where(up, y == 1, y == 0)[moved]
    implied = np.where(up, crowd, 1 - crowd)[moved]
    return {"moved": int(moved.sum()), "up": int(up.sum()), "down": int(down.sum()),
            "accuracy": float(correct.mean()), "crowd_implied": float(implied.mean()),
            "mean_abs_move": float(np.abs(p - crowd).mean())}


def report(forecasts: dict, rows: list, domains: dict, crowd_key="raw_crowd") -> dict:
    """Prints and returns the four Brier slices, the family bootstrap and direction stats per forecast."""
    y = np.array([r["label"] for r in rows])
    fam = np.array([r["family"] for r in rows])
    missing = sorted(set(fam) - set(domains))
    assert not missing, f"Families without a domain tag: {missing}"
    domain = np.array([domains[f] for f in fam])
    crowd = np.asarray(forecasts[crowd_key])
    n_pol = int((domain == "political").sum())
    print(f"{len(rows)} questions in {len(set(fam))} families; political {n_pol}, nonpolitical {len(rows) - n_pol}")
    print(f"{'forecast':<22}{'overall':>9}{'political':>11}{'nonpolit.':>11}{'fam-wtd':>9}"
          f"{'vs crowd':>10}{'95% CI (families)':>22}{'beats':>7}{'moved':>7}{'dir acc':>9}{'crowd-impl':>11}")
    out = {}
    for name, p in forecasts.items():
        p = np.asarray(p, dtype=float)
        s = slices(p, y, fam, domain)
        b = family_bootstrap(p, crowd, y, fam)
        d = direction_stats(p, crowd, y)
        out[name] = {"brier": s, "bootstrap_vs_crowd": b, "direction": d}
        acc = f"{d['accuracy']:.3f}" if d["accuracy"] is not None else "-"
        imp = f"{d['crowd_implied']:.3f}" if d["crowd_implied"] is not None else "-"
        ci = f"{b['ci95'][0]:+.4f} to {b['ci95'][1]:+.4f}"
        print(f"{name:<22}{s['overall']:>9.5f}{s['political']:>11.5f}{s['nonpolitical']:>11.5f}{s['family_weighted']:>9.5f}"
              f"{b['delta']:>+10.5f}{ci:>22}{b['beats_crowd_share']:>7.0%}{d['moved']:>7}{acc:>9}{imp:>11}")
    return out
