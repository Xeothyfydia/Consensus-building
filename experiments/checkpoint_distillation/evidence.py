"""Outcome-blind evidence ratings from Phi, with resumable per-row output."""
import json
from pathlib import Path
import re
from time import monotonic

from gpu import completion, JSON_FENCE
from pilot import save
from prompts import messages, token_ids

INSTRUCTION = (
    "Look for a reason the current crowd probability of YES is mispriced. Start from hold. "
    "First check that the fact concerns the exact person or entity, metric and target period "
    "in the YES contract. For thresholds, check the units, the inequality and any rounding rule. "
    "An earlier release above a threshold does not settle a later release. Hold if the redacted "
    "rules prevent you from matching the period. "
    "A fact favoring YES is not by itself a reason to raise: it may already justify the current "
    "price. Apply the same standard to NO. Consider the strongest reason the crowd could be right. "
    "Raise only when the cited fact supports a specific reason the given YES probability is too low. "
    "Lower only when it supports a specific reason the given YES probability is too high. "
    "If that case is weak, mixed, or depends on guessing what traders know, hold."
)


def parse_rating(raw, fact_ids):
    raw = raw.strip()
    fence = JSON_FENCE.fullmatch(raw)
    result = json.loads(fence.group(1) if fence else raw)
    if not isinstance(result, dict):
        raise ValueError("Rating must be a JSON object.")
    direction = result.get("direction")
    fact = result.get("fact")
    rationale = result.get("rationale")
    counterpoint = result.get("counterpoint")
    if direction not in ("raise", "lower", "hold"):
        raise ValueError("Expected raise, lower, or hold.")
    if (direction == "hold" and fact is not None) or (
        direction != "hold" and (type(fact) is not int or fact not in fact_ids)
    ):
        raise ValueError("Expected a displayed fact ID for a move, or null for hold.")
    if not isinstance(rationale, str) or not rationale.strip():
        raise ValueError("Expected a rationale.")
    if direction != "hold" and (not isinstance(counterpoint, str) or not counterpoint.strip()):
        raise ValueError("A proposed move must state a counterpoint.")
    return {"direction": direction, "fact": fact, "rationale": rationale.strip(),
            "counterpoint": counterpoint.strip() if direction != "hold" else None}


def rate_rows(runner, rows, output):
    output = Path(output)
    diagnostic_path = output.with_name(output.stem + "_diagnostics.json")
    ratings = json.loads(output.read_text()) if output.exists() else {}
    diagnostics = json.loads(diagnostic_path.read_text()) if diagnostic_path.exists() else {}
    pending = [row for row in rows if ratings.get(row["checkpoint_id"]) is None]
    saved = len(rows) - len(pending)
    print(f"{saved}/{len(rows)} saved; {len(pending)} pending.", flush=True)
    started = monotonic()
    for index, row in enumerate(pending, 1):
        key = row["checkpoint_id"]
        print(f"Rating {saved + index}/{len(rows)}: {key}", flush=True)
        prompt = messages(row, runner.entries, "evidence", runner.student_tokenizer, prefix=INSTRUCTION)
        if len(token_ids(runner.tokenizer, prompt)) > runner.input_token_limit:
            raise ValueError(f"Input exceeds the teacher token budget: {key}")
        displayed = re.findall(r"^\[Fact (\d+)\] (.+)$", prompt[0]["content"], re.M)
        facts = {int(number): text for number, text in displayed}
        ratings[key] = None
        if not facts:
            ratings[key] = {"direction": "hold", "fact": None,
                            "rationale": "No eligible numbered fact was displayed.", "source": "fallback"}
        else:
            attempts = diagnostics.setdefault(key, [])
            recovering = bool(attempts)
            for attempt in reversed(attempts):
                try:
                    ratings[key] = parse_rating(attempt["raw"], facts)
                except ValueError:
                    continue
                print("  Recovered a valid rating from saved text.", flush=True)
                break
            if ratings[key] is None:
                retry_prompt = [{"role": "user", "content": prompt[0]["content"] + (
                    "\n\nFormat reminder: start with { and return only JSON. "
                    "Always include a nonempty one-sentence rationale. "
                    'For hold, set "fact" and "counterpoint" to null.'
                )}]
                if len(token_ids(runner.tokenizer, retry_prompt)) > runner.input_token_limit:
                    retry_prompt = prompt
                plans = ((256, retry_prompt),) if recovering else ((128, prompt), (256, retry_prompt))
                for budget, attempt_prompt in plans:
                    raw, count = completion(runner.model, runner.tokenizer, attempt_prompt, budget)
                    error = None
                    try:
                        ratings[key] = parse_rating(raw, facts)
                    except ValueError as exc:
                        error = str(exc)
                    attempts.append({"raw": raw, "tokens": count, "limit": budget, "error": error})
                    save(diagnostic_path, diagnostics)
                    if error is None:
                        break
            if ratings[key] is not None:
                ratings[key]["source"] = "phi"
                ratings[key]["cited_fact"] = facts.get(ratings[key]["fact"])
        save(output, ratings)
        elapsed = monotonic() - started
        eta = f" | ETA {elapsed / index * (len(pending) - index) / 60:.1f}m" if index >= 3 else ""
        status = ratings[key]["direction"] if ratings[key] else "null; retry on resume"
        print(f"{saved + index}/{len(rows)} processed | {status} | elapsed {elapsed / 60:.1f}m{eta}", flush=True)
    return ratings
