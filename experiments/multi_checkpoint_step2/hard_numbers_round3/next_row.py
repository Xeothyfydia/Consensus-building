"""Gate for the expert-views test: shows a forecaster one input row at a time, in file order (sorted by forecast date).

python -X utf8 next_row.py INPUT OUTPUT  -> checks OUTPUT holds valid forecasts for the first k inputs, in order,
then prints input row k+1 (or ALL DONE). A forecast line must be a JSON object with "id" and a numeric "probability".
"""
import json
import sys
from pathlib import Path

inp = [json.loads(x) for x in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines() if x.strip()]
out_p = Path(sys.argv[2])
done = [x for x in out_p.read_text(encoding="utf-8").splitlines() if x.strip()] if out_p.exists() else []
for k, line in enumerate(done):
    try:
        r = json.loads(line)
    except json.JSONDecodeError as e:
        sys.exit(f"output line {k + 1} is not valid JSON ({e}); fix it before continuing")
    if k >= len(inp) or r.get("id") != inp[k]["id"]:
        sys.exit(f"output line {k + 1} has id {r.get('id')}, expected {inp[k]['id'] if k < len(inp) else 'nothing'}")
    p = r.get("probability")
    if not isinstance(p, (int, float)) or not 0.005 <= p <= 0.995:
        sys.exit(f"output line {k + 1} probability {p!r} must be a number in [0.005, 0.995]")
if len(done) == len(inp):
    print(f"ALL DONE: {len(done)} rows")
else:
    print(f"ROW {len(done) + 1} OF {len(inp)}")
    print(json.dumps(inp[len(done)], ensure_ascii=False, indent=1))
