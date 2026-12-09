"""CPU parser regression and paired scorer replay. Argument: expansion training_data directory."""
import gzip
import json
import re
import sys
from pathlib import Path
import numpy as np
from build import HERE, ROOT, rows
from prompts import parse_answer

def final_probability(text):
    # Require the entire final field to match, including end of string.
    answer = text.rsplit("</think>", 1)[-1]
    if "<think>" in answer or not re.search(r"(?m)^PROBABILITY: (?:0(?:\.\d+)?|1(?:\.0+)?)\s*\Z",answer):
        return None
    return parse_answer(text)["probability"]

def paired(records):
    groups = {}
    for family,c,p,y in records:
        groups.setdefault(family,[]).append([(c-y)**2,(p-y)**2])
    sums = np.array([np.sum(v,axis=0) for v in groups.values()])
    lengths = np.array([len(v) for v in groups.values()])
    draws = np.random.default_rng(42).integers(len(groups),size=(10000,len(groups)))
    out = {}
    for mode in ("checkpoint","family"):
        losses,weights = (sums,lengths) if mode=="checkpoint" else (sums/lengths[:,None],np.ones(len(groups)))
        crowd,teacher = losses.sum(axis=0)/weights.sum()
        gains = (losses[:,0]-losses[:,1])[draws].sum(axis=1)/weights[draws].sum(axis=1)
        out[mode] = dict(crowd=crowd,teacher=teacher,gain=crowd-teacher,interval=np.quantile(gains,[.025,.975]).tolist())
    return out

if __name__ == "__main__":
    for text,p in [("RATIONALE: Example.\nPROBABILITY: 0.72",.72),("<think>draft\nPROBABILITY: 0.72",None),
                   ("RATIONALE: Example.\nPROBABILITY: 10",None),("<think>draft</think>\nRATIONALE: Example.\nPROBABILITY: 0.25",.25)]:
        assert final_probability(text)==p
    data = Path(sys.argv[1])
    labels={r["event_key"]:r["label"] for r in json.loads((data/"simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json").read_text())}
    for name in ("expansion","validation_extension"):
        for k,v in json.loads((data/f"multi_checkpoint_v1/{name}_labels_DO_NOT_PROMPT.json").read_text()).items():
            labels[k]=float(v["outcome_prices"][v["outcomes"].index("Yes")])
    records=[]
    pilot=set(json.loads((HERE/"pilot_ids.json").read_text()))
    subset=[]
    for r in rows(ROOT/"training_data/multi_checkpoint_teacher/validation.jsonl"):
        p=final_probability(r["messages"][-1]["content"])
        assert p == r["teacher_probability"]
        key=r["checkpoint_id"]
        record=(r["family"],r["crowd_probability"],p,labels[key.rsplit("@",1)[0]])
        records.append(record)
        if key in pilot: subset.append(record)
    assert len(subset)==64 and len(records)==499
    full=paired(records)
    old=json.loads((ROOT/"experiments/validation_hard_numbers/scores_full_validation.json").read_text())["full_validation"]["enriched"]["brier"]
    assert abs(full["checkpoint"]["teacher"]-old["original"])<1e-12 and abs(full["checkpoint"]["crowd"]-old["crowd"])<1e-12
    (HERE/"replay.json").write_text(json.dumps(dict(saved_answers_parsed=len(records),original_teacher=full,pilot_original_teacher=paired(subset)),indent=2)+"\n")
