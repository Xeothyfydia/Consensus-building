"""Item 5: resolution-rule edge cases.

For each validation/test question:
  - extra_rules: platform rule text and settings that are NOT already in the dataset's resolution_criteria
    (Kalshi rules_primary/rules_secondary paragraphs, early-close condition, strike type; Polymarket description
    paragraphs and resolution source). Polymarket paragraphs that look like later updates or clarifications are
    dropped, because descriptions can be edited after the cutoff. No close, settlement or expiration times are used.
  - rule_precedents: up to 5 TRAIN questions, resolved before the cutoff, whose resolution criteria use the most
    similar wording (same rule template), with the crowd price, the outcome and, for Kalshi, the settled value.
Usage: python -X utf8 build_rule_precedents.py TRAIN_RES_TIMES OUT_JSONL
"""
import json
import math
import re
import sys
import urllib.parse
from collections import Counter

from common import DATA, fetch_json, jl, questions, utc
from fetch_market_behaviour import KALSHI

UPD = re.compile(r"\b(update|updated|clarification|clarified|edit|note from|addendum)\b", re.I)


def paras(s):
    return [p.strip() for p in re.split(r"\n\s*\n|\n", s or "") if p.strip()]


def norm(s):
    return re.sub(r"\W+", " ", s.lower()).strip()


def kalshi_market(ident):
    m = fetch_json(f"{KALSHI}/markets/{ident}", "kmarket") or fetch_json(f"{KALSHI}/historical/markets/{ident}", "khmarket")
    return (m or {}).get("market")


def extra_rules(q):
    plat, ident = q["event_key"].split(":", 1)
    have = norm(q.get("resolution_criteria") or "")
    rec = {}
    if plat == "kalshi":
        m = kalshi_market(ident)
        if not m:
            return None
        text = paras(m.get("rules_primary")) + paras(m.get("rules_secondary"))
        rec["rule_paragraphs_not_in_criteria"] = [p for p in text if norm(p) and norm(p) not in have]
        for k in ("early_close_condition", "can_close_early", "strike_type", "floor_strike", "cap_strike",
                  "settlement_timer_seconds"):
            if m.get(k) not in (None, ""):
                rec[k] = m[k]
    elif plat == "polymarket":
        obj = fetch_json("https://gamma-api.polymarket.com/markets?" + urllib.parse.urlencode(
            {"condition_ids": ident, "closed": "true"}), "pmarket") or fetch_json(
            "https://gamma-api.polymarket.com/markets?" + urllib.parse.urlencode({"condition_ids": ident}), "pmarket_open")
        if not obj:
            return None
        ps = paras(obj[0].get("description"))
        rec["rule_paragraphs_not_in_criteria"] = [p for p in ps if norm(p) not in have and not UPD.search(p)]
        rec["dropped_possible_later_updates"] = sum(bool(UPD.search(p)) for p in ps)
        if obj[0].get("resolutionSource"):
            rec["resolution_source"] = obj[0]["resolutionSource"]
    else:
        return None
    return rec if any(v for k, v in rec.items() if k != "dropped_possible_later_updates") else None


res_t = json.load(open(sys.argv[1]))
train = []
for r in jl(DATA / "train.jsonl"):
    t = res_t.get(r["event_key"])
    if not t:
        continue
    plat, ident = r["event_key"].split(":", 1)
    settled = None
    if plat == "kalshi":
        m = kalshi_market(ident) or {}
        settled = m.get("expiration_value") or None
    train.append({"q": r["input"]["question"], "crit": r["input"].get("resolution_criteria") or "", "platform": plat,
                  "crowd": float(r["crowd_probability"]), "y": int(r["label"]), "resolved": utc(t),
                  "asof": r["input"]["forecast_as_of_utc"][:10], "settled_value": settled})
TOK = re.compile(r"[a-z]+")  # words only: template wording, not numbers or dates


def toks(s):
    return [w for w in TOK.findall(s.lower()) if len(w) > 2]


df = Counter(w for t in train for w in set(toks(t["crit"])))
N = len(train)


def vec(s):
    c = Counter(toks(s))
    v = {w: (1 + math.log(n)) * math.log((N + 1) / (df.get(w, 0) + 1)) for w, n in c.items()}
    nrm = math.sqrt(sum(x * x for x in v.values())) or 1
    return {w: x / nrm for w, x in v.items()}


tv = [vec(t["crit"]) for t in train]
out = open(sys.argv[2], "w", encoding="utf-8")
n_rules = n_prec = 0
for qid, q in sorted(questions().items()):
    cut = utc(q["crowd_observed_at_utc"])
    v = vec(q.get("resolution_criteria") or "")
    sims = sorted(((sum(v.get(w, 0) * x for w, x in tv[i].items()), i) for i, t in enumerate(train)
                   if t["resolved"] < cut), reverse=True)[:5]
    prec = [{"question": train[i]["q"], "resolution_criteria_excerpt": train[i]["crit"][:400],
             "forecast_date": train[i]["asof"], "crowd": train[i]["crowd"], "outcome": "Yes" if train[i]["y"] else "No",
             **({"settled_value": train[i]["settled_value"]} if train[i]["settled_value"] else {}),
             "template_similarity": round(s, 2)} for s, i in sims if s >= 0.3]
    rec = {"extra_rules": extra_rules(q), "rule_precedents": prec}
    n_rules += rec["extra_rules"] is not None
    n_prec += bool(prec)
    has = rec["extra_rules"] or prec
    out.write(json.dumps({"id": qid, "rules_and_precedents": rec if has else None}, ensure_ascii=False) + "\n")
print({"with_extra_rules": n_rules, "with_precedents": n_prec})
