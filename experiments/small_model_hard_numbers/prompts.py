"""Prompt, answer format and parser for the small-model hard-number test.

Two arms, identical except for the hard-number block:
  with_hn: question, resolution criteria, dated timeline, crowd price, then the audited hard numbers and the
           same guidance the blinded Claude forecasters had (item3_text.txt of rounds 2 and 3).
  no_hn:   the same without the hard numbers and without the hard-number guidance.
Outcomes are never read here.
"""
import re

SYSTEM_PROMPT = (
    "You are a careful forecaster. You adjust a prediction market's probability for a yes/no question. "
    "The crowd price already reflects public information and is hard to beat, so you move away from it only "
    "for a clear, specific reason you can point to in the text you are given."
)

HN_GUIDANCE = (
    "The hard numbers below give the latest hard data for this question (prices, rates, official statistics, "
    "counts), gathered from official releases, data archives and dated reports, each published before today. "
    "Each data point has the series, its source, the value and unit, the period it describes, the date it was "
    "published and a short note; the summary sets the latest values against the question's threshold.\n"
    "Things that can make a crowd price wrong: the crowd not having caught up with the latest print, nowcast or "
    "futures move; a threshold that is much closer to (or further from) the current value than the price "
    "implies, given how much the series typically moves in the time left; and a resolution source or "
    "measurement date that differs from the commonly quoted figure (e.g. rounding to one decimal, strict vs "
    "non-strict inequality). Work out how far the latest value is from the threshold in units of the series' "
    "typical move over the time remaining, and compare that with the crowd price. Market-implied odds quoted in "
    "the data are themselves crowd-like and usually already priced."
)

ANSWER_FORMAT = (
    "End your reply with exactly this format and nothing after it:\n"
    "RATIONALE: <at most 80 words: the specific facts that matter, whether the crowd already reflects them, "
    "and the size and direction of any adjustment>\n"
    "PROBABILITY: <your probability that the question resolves Yes, a decimal between 0 and 1>"
)

_URL = re.compile(r"\s*https?://\S+")


def format_hard_numbers(hn):
    lines = []
    for d in hn.get("data_points") or []:
        source = _URL.sub("", str(d.get("source", ""))).strip(" ;,")
        unit = f" {d['unit']}" if d.get("unit") not in (None, "", "text") else ""
        note = f" Note: {d['note']}" if d.get("note") else ""
        lines.append(f"- {d.get('series')} ({source}): {d.get('value')}{unit}; period {d.get('observed')}, "
                     f"published {d.get('published')}.{note}")
    if hn.get("summary"):
        lines.append(f"Summary: {hn['summary']}")
    return "\n".join(lines)


def user_prompt(row, arm):
    assert arm in ("with_hn", "no_hn"), arm
    today = row["forecast_as_of_utc"][:10]
    crowd = row["crowd_probability_yes"]
    parts = [f"Today is {today}. Use only the information below and what was known before today.\n",
             row["input"].strip() + "\n"]
    if arm == "with_hn":
        parts.append("HARD NUMBERS\n" + HN_GUIDANCE + "\n\n" + format_hard_numbers(row["hard_numbers"]) + "\n")
    parts.append(
        f"The crowd probability for Yes is {crowd:.3f}. Check the exact resolution rules (deadlines, thresholds, "
        "measurement source), how much time is left and what would have to happen for Yes"
        + (", and what the hard numbers add" if arm == "with_hn" else "")
        + ". Stay at the crowd's number unless you have a clear, specific reason to move, and keep any move in "
        "proportion to how strong that reason is.\n\n" + ANSWER_FORMAT)
    return "\n".join(parts)


def messages(row, arm):
    return [{"role": "system", "content": SYSTEM_PROMPT}, {"role": "user", "content": user_prompt(row, arm)}]


_PROB = re.compile(r"PROBABILITY:\s*\**\s*([01](?:\.\d+)?|\.\d+)\s*(%?)", re.IGNORECASE)
_PCT = re.compile(r"PROBABILITY:\s*\**\s*(\d{1,3}(?:\.\d+)?)\s*%", re.IGNORECASE)


def split_thinking(text):
    if "</think>" in text:
        thinking, answer = text.rsplit("</think>", 1)
        return thinking.replace("<think>", "").strip(), answer.strip()
    return "", text.strip()


def parse_answer(text):
    """Returns probability (or None), rationale, thinking and an error code (None when fine)."""
    thinking, answer = split_thinking(text)
    if "<think>" in text and "</think>" not in text:
        return {"probability": None, "rationale": "", "thinking": text, "error": "unfinished_thinking"}
    probability = None
    pct = list(_PCT.finditer(answer))
    dec = list(_PROB.finditer(answer))
    if pct and (not dec or pct[-1].start() >= dec[-1].start()):
        probability = float(pct[-1].group(1)) / 100
    elif dec:
        value = float(dec[-1].group(1))
        probability = value / 100 if dec[-1].group(2) == "%" else value
    if probability is None or not (0 <= probability <= 1):
        return {"probability": None, "rationale": "", "thinking": thinking, "error": "no_probability"}
    match = re.search(r"RATIONALE:\s*(.*?)\s*PROBABILITY:", answer, re.IGNORECASE | re.DOTALL)
    return {"probability": probability, "rationale": match.group(1).strip() if match else "",
            "thinking": thinking, "error": None}
