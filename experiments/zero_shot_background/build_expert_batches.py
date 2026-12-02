"""Test 4: expert views. Merges the expert-view searches (cloud pass + Wayback pass on the user's computer),
audits dates, and builds forecast batches that add an `expert_views` field to the mispricing-test inputs.

Audit: an expert entry is dropped unless its published date AND its Wayback capture date (when given) are strictly
before the row's forecast date. Entries are deduped by url (max 4 per row, order kept).

Batches keep the mispricing test's composition (no topic group with two forecast dates in one batch), sorted by
forecast date. Forecasters must read them one row at a time with next_row.py (forecast written before the next row
is shown), so no question is forecast after reading text dated later than its own forecast date.

Usage: python -X utf8 build_expert_batches.py CLOUD_DIR RC_DIR MISPRICING_DIR KEY_JSON OUT_DIR VIEWS_OUT AUDIT_OUT
"""
import json
import re
import sys
from pathlib import Path

def jl(p):
    return [json.loads(x) for x in Path(p).read_text(encoding="utf-8").splitlines() if x.strip()]


cloud_dir, rc_dir, mis_dir, key_path, out_dir, views_out, audit_out = map(Path, sys.argv[1:8])
key = json.loads(key_path.read_text(encoding="utf-8"))
items = [x for p in sorted(mis_dir.glob("batch_*.jsonl")) for x in jl(p)]
asof = {it["id"]: it["forecast_as_of_utc"][:10] for it in items}

found = {}
for p in sorted(cloud_dir.glob("*.jsonl")) + sorted(rc_dir.glob("part_*.jsonl")):
    for r in jl(p):
        found.setdefault(r["id"], []).extend(r.get("experts", []))

audit, views = [], {}
for i in sorted(asof):
    kept, urls = [], set()
    for e in found.get(i, []):
        d = asof[i].replace("-", "")
        wb = re.search(r"/web/(\d{8})", e.get("wayback") or "")
        why = None
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(e.get("published", ""))) or e["published"] >= asof[i]:
            why = f"published {e.get('published')} not before asof {asof[i]}"
        elif wb and wb.group(1) >= d:
            why = f"wayback capture {wb.group(1)} not before asof {asof[i]}"
        elif e.get("url") in urls:
            why = "duplicate url"
        elif len(kept) >= 4:
            why = "over cap of 4"
        if why:
            audit.append({"id": i, "who": e.get("who"), "url": e.get("url"), "dropped": why})
            continue
        urls.add(e.get("url"))
        kept.append(e)
    views[i] = kept
Path(views_out).write_text("".join(json.dumps({"id": i, "experts": views[i]}, ensure_ascii=False) + "\n"
                                   for i in sorted(views)), encoding="utf-8")

# Batches: same composition as the mispricing test, rows sorted by forecast date. Forecasters read rows one at a
# time through next_row.py, which reveals row k+1 only after forecast k is written, so every row read before a
# question has a forecast date (and expert views) no later than that question's own date: no forward exposure.
by_id = {it["id"]: it for it in items}
out_dir.mkdir(parents=True, exist_ok=True)
sizes = []
for p in sorted(mis_dir.glob("batch_*.jsonl")):
    rows = []
    for i in sorted((x["id"] for x in jl(p)), key=lambda i: (asof[i], i)):
        r = dict(by_id[i])
        r["expert_views"] = [{f: e.get(f) for f in ("who", "credentials", "published", "view", "stated_probability", "leans")}
                             for e in views[i]]
        rows.append(r)
    sizes.append(len(rows))
    (out_dir / p.name).write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
summary = {"rows": len(asof), "rows_with_views": sum(bool(v) for v in views.values()),
           "experts_kept": sum(len(v) for v in views.values()), "dropped": len(audit),
           "batches": sizes}
Path(audit_out).write_text(json.dumps({"summary": summary, "dropped": audit}, ensure_ascii=False, indent=1),
                           encoding="utf-8")
print(json.dumps(summary))
