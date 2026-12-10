"""Run both frozen prompt arms on one allocated H100."""
import json, sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/"teacher_cpu_preflight"))
from h100_pilot import main
rows=[]
for row in map(json.loads,(here/"pairs.jsonl").read_text().splitlines()):
    for arm in ("baseline","release_price"):
        messages=[dict(m) for m in row["messages"]]
        if arm=="release_price":
            marker="The crowd probability for Yes is "
            assert messages[-1]["content"].count(marker)==1
            messages[-1]["content"]=messages[-1]["content"].replace(marker,row["extra"]+"\n\n"+marker)
        rows.append(dict(checkpoint_id=arm+"/"+row["id"],messages=messages))
if __name__=="__main__":
    main(Path(sys.argv[1]),rows)
