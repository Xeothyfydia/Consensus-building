"""Compare rendered training timelines against visible source entries from c71f235."""
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from verify import HERE,load

def audit(full):
    with (full/"timelines.jsonl").open() as f:
        source={r["entry_id"]:r for r in map(json.loads,f)}
    with (full/"checkpoints.jsonl").open() as f:
        metadata={r["checkpoint_id"]:r for r in map(json.loads,f)}
    with (full.parent/"expansion_evidence.jsonl").open() as f:
        additions={r["checkpoint_id"]:r["evidence"] for r in map(json.loads,f)}
    mapped=[]
    checks=Counter()
    review=[]
    for r in load(HERE/"train.jsonl.gz"):
        k=r["checkpoint_id"]
        m=metadata[k]
        cutoff=min(datetime.fromisoformat(m[key]) for key in ("crowd_observed_at_utc","as_of_utc"))
        visible=defaultdict(list)
        for entry in m["visible_entry_ids"]:
            item=source[entry]
            visible[" ".join(item["text"].split())].append(item)
        text=r["messages"][1]["content"].partition("Timeline (oldest first):")[2].partition("\nAs of ")[0]
        for day,fact in re.findall(r"^- (\d{4}-\d\d-\d\d): (.*)",text,re.M):
            assert datetime.fromisoformat(day+"T23:59:59.999999+00:00") < cutoff,k
            matches=visible[" ".join(fact.split())]
            valid=[m for m in matches if datetime.fromisoformat(m["public_at_utc"]) < cutoff]
            if matches and not valid:
                raise ValueError(f"Source entry is later than cutoff for {k}")
            if valid:
                checks["matched_visible_source_before_quote"]+=1
            elif any(e["text"]==fact for e in additions.get(k,[])):
                item=next(e for e in additions[k] if e["text"]==fact)
                assert item["source_url"] and datetime.fromisoformat(item["published_at_utc"]) < cutoff
                mapped.append([k,day,fact,item["source_url"],item["published_at_utc"]])
                checks["matched_expansion_evidence_before_quote"]+=1
            else:
                checks["rendered_date_before_quote_needs_source_mapping"]+=1
                review.append([k,day,fact])
    with (HERE/"timeline_expansion_lineage.csv").open("w") as f:
        w=csv.writer(f);w.writerow(["checkpoint_id","rendered_date","rendered_fact","source_url","published_at_utc"]);w.writerows(mapped)
    with (HERE/"timeline_source_review.csv").open("w") as f:
        w=csv.writer(f);w.writerow(["checkpoint_id","rendered_date","rendered_fact"]);w.writerows(review)
    result=dict(checks,review_checkpoints=len({r[0] for r in review}),review_unique_lines=len({tuple(r[1:]) for r in review}))
    (HERE/"timeline_audit.json").write_text(json.dumps(result,indent=2)+"\n")
    print(result)

if __name__=="__main__":
    audit(Path(sys.argv[1]))
