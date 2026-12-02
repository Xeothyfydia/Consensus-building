"""Item 4: track records and base rates from the TRAIN split (500 labelled questions), never validation/test.

For each validation/test question, only train questions that had RESOLVED before its cutoff (platform settlement or
close time) are used:
  - crowd calibration: how often train questions with a similar crowd price (same platform, then all platforms)
    resolved Yes, overall and for deadline-style questions ("by", "before");
  - the 5 most similar resolved train questions (TF-IDF on question + family), with their crowd price and outcome.
Usage: python -X utf8 build_base_rates.py TRAIN_RES_TIMES OUT_JSONL
"""
import json
import math
import re
import sys
from collections import Counter

from common import DATA, jl, questions, utc

res_t = json.load(open(sys.argv[1]))
train = []
for r in jl(DATA / "train.jsonl"):
    t = res_t.get(r["event_key"])
    if not t:
        continue
    train.append({"q": r["input"]["question"], "family": r["family"], "platform": r["event_key"].split(":")[0],
                  "crowd": float(r["crowd_probability"]), "y": int(r["label"]), "resolved": utc(t),
                  "asof": r["input"]["forecast_as_of_utc"][:10],
                  "deadline": bool(re.search(r"\b(by|before)\b", r["input"]["question"], re.I))})
TOK = re.compile(r"[a-z0-9]+")
STOP = set("the a an of in on at to for by will be is are and or than with from this that 2026 2027 before after".split())


def toks(s):
    return [w for w in TOK.findall(s.lower()) if w not in STOP and len(w) > 1]


df = Counter(w for t in train for w in set(toks(t["q"] + " " + t["family"].replace("-", " "))))
N = len(train)


def vec(s):
    c = Counter(toks(s))
    v = {w: (1 + math.log(n)) * math.log((N + 1) / (df.get(w, 0) + 1)) for w, n in c.items()}
    norm = math.sqrt(sum(x * x for x in v.values())) or 1
    return {w: x / norm for w, x in v.items()}


tv = [vec(t["q"] + " " + t["family"].replace("-", " ")) for t in train]


def bucket(p):
    edges = [0, 0.05, 0.15, 0.3, 0.45, 0.55, 0.7, 0.85, 0.95, 1.0001]
    for lo, hi in zip(edges, edges[1:]):
        if lo <= p < hi:
            return lo, min(hi, 1.0)


def cal(rows, p):
    lo, hi = bucket(p)
    s = [r for r in rows if lo <= r["crowd"] < hi]
    if not s:
        return None
    return {"crowd_range": [lo, round(hi, 2)], "n": len(s), "mean_crowd": round(sum(r["crowd"] for r in s) / len(s), 3),
            "yes_rate": round(sum(r["y"] for r in s) / len(s), 3)}


out = open(sys.argv[2], "w", encoding="utf-8")
for qid, q in sorted(questions().items()):
    cut = utc(q["crowd_observed_at_utc"])
    plat = q["event_key"].split(":")[0]
    pool = [t for t in train if t["resolved"] < cut]
    p = q["crowd_probability"]
    dl = bool(re.search(r"\b(by|before)\b", q["question"], re.I))
    v = vec(q["question"] + " " + q["family"].replace("-", " "))
    sims = sorted(((sum(v.get(w, 0) * x for w, x in tv[i].items()), i) for i, t in enumerate(train)
                   if t["resolved"] < cut), reverse=True)[:5]
    rec = {"train_questions_resolved_before_cutoff": len(pool),
           "calibration_same_platform": cal([t for t in pool if t["platform"] == plat], p),
           "calibration_all_platforms": cal(pool, p),
           "calibration_deadline_questions" if dl else "calibration_non_deadline_questions": cal([t for t in pool if t["deadline"] == dl], p),
           "most_similar_resolved_train_questions": [
               {"question": train[i]["q"], "forecast_date": train[i]["asof"], "crowd": train[i]["crowd"],
                "outcome": "Yes" if train[i]["y"] else "No", "similarity": round(s, 2)} for s, i in sims if s > 0.05]}
    out.write(json.dumps({"id": qid, "base_rates": rec if pool else None}, ensure_ascii=False) + "\n")
print("written")
