"""Rebuild model inputs from the pinned checkpoint and eligible timeline."""
from datetime import timedelta
import re

from pilot import CALENDAR, DATA, MC, blob, iso, later_date, lines

INSTRUCTION = "Forecast the probability of YES using this information only. Use the crowd as your starting point."
RESPONSE = {
    "rationale": 'Return one JSON object with "probability" first (a number in [0,1]), then "rationale" (one sentence, at most 30 words). Start with {.',
    "probability": 'Return only JSON with a numeric "probability" in [0,1].',
    "direction": "Answer Raise, Lower, or Hold.",
    "fact": "Does the dated fact favor YES, NO, or neither? Answer Yes, No, or Hold.",
    "evidence": (
        'Return only one JSON object with "direction" ("hold", "lower", or "raise"), '
        '"fact" (integer ID of one displayed fact, or null for hold), "rationale" '
        '(one sentence; for a move, explain why the current crowd probability is '
        'too high or too low), and "counterpoint" (one short sentence stating the '
        'strongest reason to leave the crowd unchanged, or null for hold).'
    ),
    "outcome": "Answer Yes or No.",
}
OUTCOME_SOURCE = re.compile(r"\bOutcome verified from\b.*", re.I)
RELATIVE_DEADLINE = re.compile(
    r"\b(?:within|in|before|after)\s+\d+\s+(?:business\s+)?(?:days?|weeks?|months?|years?)\b"
    r"|\b(?:by|before|through|until)\s+(?:the\s+)?(?:end|close|last day)\b",
    re.I,
)


def redact(text):
    return RELATIVE_DEADLINE.sub("[timing redacted]", CALENDAR.sub("[date]", OUTCOME_SOURCE.sub("", text)))


def timeline_index():
    return {row["entry_id"]: row for row in lines(blob(DATA, MC + "timelines.jsonl"))}


def messages(row, entries, mode, tokenizer, limit=896, fact=None, prefix=None):
    when = iso(row["as_of_utc"])
    sections = re.split(r"\n\n(?=Timeline \(|As of [0-9])", row["input"], maxsplit=1)
    base = redact(sections[0])
    if "[date]" in base or "[timing redacted]" in base:
        base += (
            "\n\nCalendar and timing details are hidden. Apply the threshold to the "
            "observation or period specified by the contract. If the contract asks about "
            "a future observation, earlier readings are evidence only and cannot settle it."
        )
    facts = row["facts"]
    if row["family"] == "us-midterms-2026" and not row["hard"]:
        facts = []
    if mode == "evidence":
        facts = [f"[Fact {index}] {text}" for index, text in enumerate(facts[:8], 1)]
    if mode == "fact":
        facts = [fact]
    timeline = []
    if mode != "fact":
        for identifier in row["visible_entry_ids"]:
            entry = entries[identifier]
            published = iso(entry["public_at_utc"])
            if entry["event_key"] == row["event_key"] and published <= when - timedelta(days=1):
                if not later_date(entry["text"], when.date()):
                    timeline.append((published, redact(entry["text"])))
        timeline.sort()
    while True:
        body = [base, f"Crowd probability: {row['crowd_probability']:.6f}"]
        if facts:
            body.append("Dated facts:\n" + "\n".join(facts))
        if timeline:
            body.append("Timeline:\n" + "\n".join(f"{stamp.date()}: {text}" for stamp, text in timeline))
        result = [{"role": "user", "content": "\n\n".join([prefix or INSTRUCTION, *body, RESPONSE[mode]])}]
        if len(token_ids(tokenizer, result)) <= limit:
            return result
        if timeline:
            timeline.pop(0)
        elif len(facts) > 1:
            facts = facts[:-1]
        else:
            raise ValueError(f"Required input exceeds token budget: {row['checkpoint_id']}")


def token_ids(tokenizer, conversation, generation=True):
    options = {"enable_thinking": False} if getattr(tokenizer, "forecasting_no_think", False) else {}
    return tokenizer.apply_chat_template(conversation, tokenize=True, add_generation_prompt=generation,
                                         return_dict=False, **options)
