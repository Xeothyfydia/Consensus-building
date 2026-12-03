"""Leak-filter the state facts / hard numbers gathered on the user's computer for the teacher's train and validation
questions (rows from select_teacher_fact_rows.py), and write per-question fact files for the teacher rerun.

Leak rule (same as checkpoints/build_cp_state_facts.py), against each row's cutoff = crowd_observed_at_utc date:
  - keep a fact only if "published" is before the cutoff date, or on the cutoff day when its note says it precedes
    the cutoff;
  - the gatherer's free-text "notes" are always dropped; the summary is kept only if no fact was dropped;
  - ISO dates on or after the cutoff day are removed from a fact's "source" text (later Wikipedia revision ids etc.);
  - second leak scan: any kept fact or summary whose fact/value/note text contains an ISO date (YYYY-MM-DD) on or
    after the cutoff day is dropped (the summary too), unless the text uses schedule words (scheduled, deadline,
    release date, election day, ...) or the (id, fact label) pair is listed in scan_ok.json, because the date is a
    schedule known before the cutoff. Every flag, allowed or dropped, is written to leak_scan.txt for review.

Usage: python -X utf8 teacher_facts/build_teacher_facts.py [RAW_JSONL]
Writes teacher_facts/state_facts_train.jsonl and state_facts_validation.jsonl, one line per question:
  {"id", "event_key", "family", "crowd_observed_at_utc", "state_facts": {"facts": [...], "summary"?} | null}
and format_state_facts(rec) below renders one record as prompt text.
"""
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ISO = re.compile(r"(20\d\d-\d\d-\d\d)")
SCHED = re.compile(r"schedul|due |deadline|set for|will be held|planned|expected on|election day|release date|to be released|next release|calendar", re.I)
LATE = re.compile(r"\s*\(?(?:rev(?:ision)?\s+)?(20\d\d-\d\d-\d\d)(?:T[\d:]+Z)?\)?")
FIELDS = ("fact", "source", "value", "observed", "published", "note")

PROMPT_INTRO = (
    "State facts: dated, checkable facts about the state of the race or situation (polls, ratings, filings, official "
    "records, schedules, and for numeric questions the latest values of the data series), each published before today. "
    "Each line gives the fact, its value, the date it describes, the date it was published and the source."
)


def format_state_facts(rec):
    """Prompt text for one question's state_facts record, or "" when there is none."""
    sf = rec.get("state_facts") if rec else None
    if not sf or not sf.get("facts"):
        return ""
    lines = [PROMPT_INTRO]
    for f in sf["facts"]:
        dates = f"observed {f.get('observed') or '?'}, published {f.get('published') or '?'}"
        note = f" ({f['note']})" if f.get("note") else ""
        lines.append(f"- {f.get('fact', '')}: {f.get('value', '')} [{dates}; source: {f.get('source', '')}]{note}")
    if sf.get("summary"):
        lines.append(f"Summary of these facts as of today: {sf['summary']}")
    return "\n".join(lines)


def main():
    rows = {r["id"]: r for r in map(json.loads, (HERE / "teacher_fact_rows.jsonl").read_text(encoding="utf-8").splitlines()) if r}
    raw_path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "raw" / "teacher_facts_raw.jsonl"
    raw = {}
    for line in raw_path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            r = json.loads(html.unescape(line))
            raw[r["id"]] = r
    ok_path = HERE / "scan_ok.json"
    scan_ok = {tuple(x) for x in json.loads(ok_path.read_text(encoding="utf-8"))} if ok_path.exists() else set()

    stats = {"rows_gathered": 0, "facts": 0, "kept": 0, "dropped_date": 0, "dropped_scan": 0, "summaries_dropped": 0,
             "sources_cleaned": 0, "unknown_ids": 0}
    flags, out = [], {}
    for rid, r in raw.items():
        if rid not in rows:
            stats["unknown_ids"] += 1
            continue
        stats["rows_gathered"] += 1
        cday = rows[rid]["crowd_observed_at_utc"][:10]
        keep, dropped = [], 0
        for d in r.get("data") or []:
            stats["facts"] += 1
            pub = str(d.get("published") or "")[:10]
            if not (pub and (pub < cday or (pub == cday and "precedes" in (d.get("note") or "")))):
                stats["dropped_date"] += 1
                dropped += 1
                continue
            f = {k: d[k] for k in FIELDS if k in d}
            if f.get("source"):
                new = LATE.sub(lambda m: m.group(0) if m.group(1) < cday else "", str(f["source"]))
                stats["sources_cleaned"] += new != f["source"]
                f["source"] = new
            late = sorted({x for k in ("fact", "value", "note", "observed") for x in ISO.findall(str(f.get(k) or "")) if x >= cday})
            if late:
                text = " ".join(str(f.get(k) or "") for k in ("fact", "value", "note"))
                allowed = (rid, f.get("fact", "")) in scan_ok or bool(SCHED.search(text))
                flags.append(f"{rid}\tcutoff {cday}\t{'ALLOWED' if allowed else 'DROPPED'}\t{late}\t{f.get('fact')}: {str(f.get('value'))[:200]}")
                if not allowed:
                    stats["dropped_scan"] += 1
                    dropped += 1
                    continue
            keep.append(f)
        stats["kept"] += len(keep)
        rec = {"facts": keep}
        summ = r.get("summary") or ""
        late_s = [x for x in ISO.findall(summ) if x >= cday]
        if late_s:
            flags.append(f"{rid}\tcutoff {cday}\tSUMMARY DROPPED\t{late_s}\t{summ[:200]}")
        if summ and not dropped and not late_s:
            rec["summary"] = summ
        elif summ:
            stats["summaries_dropped"] += 1
        out[rid] = rec if keep else None

    for split in ("train", "validation"):
        with open(HERE / f"state_facts_{split}.jsonl", "w", encoding="utf-8") as fh:
            for rid in sorted(i for i, r in rows.items() if r["split"] == split):
                r = rows[rid]
                fh.write(json.dumps({"id": rid, "event_key": r["event_key"], "family": r["family"],
                                     "crowd_observed_at_utc": r["crowd_observed_at_utc"], "state_facts": out.get(rid)},
                                    ensure_ascii=False) + "\n")
    (HERE / "leak_scan.txt").write_text("\n".join(flags) + ("\n" if flags else ""), encoding="utf-8")
    with_data = {s: sum(out.get(i) is not None for i, r in rows.items() if r["split"] == s) for s in ("train", "validation")}
    missing = sorted(set(rows) - set(raw))
    print(stats, "with facts", with_data, "not gathered", len(missing), "flags", len(flags))


if __name__ == "__main__":
    main()
