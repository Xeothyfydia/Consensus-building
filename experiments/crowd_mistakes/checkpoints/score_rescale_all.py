"""Score the pre-registered rescaling retest (see rescale_all_checkpoints.py) once forecasts/rescale_all.jsonl is committed.
Labels: training_data/simple_forecasting_v1/verification/{train,validation,test}.jsonl by event_key. Rows whose
event has no label there are left out and counted.
Usage: python -X utf8 checkpoints/score_rescale_all.py FORECASTS_JSONL OUT_TXT
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "zero_shot_background"))
from common import DATA, jl  # noqa: E402
from zs_metrics import boot  # noqa: E402

lab = {r["event_key"]: int(r["label"]) for f in ("train", "validation", "test") for r in jl(DATA / f"{f}.jsonl")}
F = jl(sys.argv[1])
rows = [r for r in F if r["event_key"] in lab]
lines = [f"{len(F)} rows, {len(rows)} with a label ({len({r['event_key'] for r in rows})} events)"]


def cmp(name, rs, key="probability"):
    if len(rs) < 5:
        return
    a = np.array([r[key] for r in rs]); b = np.array([r["crowd"] for r in rs])
    t = np.array([lab[r["event_key"]] for r in rs], float)
    d = (a - t) ** 2 - (b - t) ** 2
    ev = boot(d, np.array([r["event_key"] for r in rs])); fa = boot(d, np.array([r["family"] for r in rs]))
    lines.append(f"  {name:40s} n={len(rs):4d} ev={len({r['event_key'] for r in rs}):3d}  {((a - t) ** 2).mean():.5f} vs "
                 f"{((b - t) ** 2).mean():.5f}  d {d.mean():+.5f} event-CI [{ev['ci95'][0]:+.5f},{ev['ci95'][1]:+.5f}] "
                 f"{ev['share_better']:.0%} | family-CI [{fa['ci95'][0]:+.5f},{fa['ci95'][1]:+.5f}] {fa['share_better']:.0%}")


for r in rows:
    r["shrink_only"] = r["probability"] if (r["group_sum"] or 0) > 1 else r["crowd"]
ch = [r for r in rows if abs(r["probability"] - r["crowd"]) > 1e-9]
lines.append("\n=== PRIMARY: rescale vs crowd, all labelled rows")
cmp("all rows", rows)
lines.append("\n=== secondary")
cmp("shrink-only (sum > 1), all rows", rows, "shrink_only")
cmp("changed rows", ch)
for dom in ("political", "nonpolitical"):
    cmp(f"changed, {dom}", [r for r in ch if r["domain"] == dom])
for sp in ("train", "validation", "test"):
    cmp(f"changed, split={sp}", [r for r in ch if r["split"] == sp])
cmp("changed, excluding us-midterms-2026", [r for r in ch if r["family"] != "us-midterms-2026"])
for lo, hi in ((0, 1), (1, 1.1), (1.1, 1.3), (1.3, 99)):
    cmp(f"changed, sum in [{lo}, {hi})", [r for r in ch if lo <= r["group_sum"] < hi])
print("\n".join(lines))
Path(sys.argv[2]).write_text("\n".join(lines) + "\n", encoding="utf-8")
