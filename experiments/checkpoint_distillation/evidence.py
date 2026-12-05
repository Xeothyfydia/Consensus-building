"""Outcome-blind evidence ratings from Phi, with resumable per-row output."""
import json
from pathlib import Path
import re
from time import monotonic

from gpu import completion, JSON_FENCE
from pilot import save
from prompts import messages, token_ids

INSTRUCTION = (
    "Assess whether dated evidence supports raising, lowering, or holding the current "
    "probability of YES. Consider the exact resolution condition and the crowd probability. "
    "Identify evidence and direction only."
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
    if direction not in ("raise", "lower", "hold"):
        raise ValueError("Expected raise, lower, or hold.")
    if (direction == "hold" and fact is not None) or (
        direction != "hold" and (type(fact) is not int or fact not in fact_ids)
    ):
        raise ValueError("Expected a displayed fact ID for a move, or null for hold.")
    if not isinstance(rationale, str) or not rationale.strip():
        raise ValueError("Expected a rationale.")
    return {"direction": direction, "fact": fact, "rationale": rationale.strip()}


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
            raise ValueError(f"Input exceeds Phi's token budget: {key}")
        displayed = re.findall(r"^\[Fact (\d+)\] (.+)$", prompt[0]["content"], re.M)
        facts = {int(number): text for number, text in displayed}
        ratings[key] = None
        if not facts:
            ratings[key] = {"direction": "hold", "fact": None,
                            "rationale": "No eligible numbered fact was displayed.", "source": "fallback"}
        else:
            for budget in (128, 256):
                raw, count = completion(runner.model, runner.tokenizer, prompt, budget)
                error = None
                try:
                    ratings[key] = parse_rating(raw, facts)
                    ratings[key]["source"] = "phi"
                    ratings[key]["cited_fact"] = facts.get(ratings[key]["fact"])
                except ValueError as exc:
                    error = str(exc)
                diagnostics.setdefault(key, []).append({"raw": raw, "tokens": count, "limit": budget, "error": error})
                save(diagnostic_path, diagnostics)
                save(output, ratings)
                if error is None:
                    break
        save(output, ratings)
        elapsed = monotonic() - started
        eta = f" | ETA {elapsed / index * (len(pending) - index) / 60:.1f}m" if index >= 3 else ""
        status = ratings[key]["direction"] if ratings[key] else "null; retry on resume"
        print(f"{saved + index}/{len(rows)} processed | {status} | elapsed {elapsed / 60:.1f}m{eta}", flush=True)
    return ratings
