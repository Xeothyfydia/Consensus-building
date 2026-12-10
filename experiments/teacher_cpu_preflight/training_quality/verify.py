"""Independently compare the saved training revision with base and canonical split metadata."""
import csv
import gzip
import hashlib
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from build import HERE


def load(path):
    with gzip.open(path,"rt",encoding="utf-8") as stream:
        return list(map(json.loads,stream))


def verify(canonical_path):
    filename = HERE/"train.jsonl.gz"
    before = load(HERE.parent/"enriched_training/train.jsonl.gz")
    after = load(filename)
    assert len(after) == len(before) == 2071
    with canonical_path.open() as stream:
        canonical = {r["checkpoint_id"]:r for r in map(json.loads,stream)}
    assert len(canonical) == 3013
    with (HERE/"reporting_corrections.csv").open() as stream:
        fixes = {r["checkpoint_id"]:r for r in csv.DictReader(stream)}
    split_groups = defaultdict(set)
    for k,r in canonical.items():
        key = fixes[k]["reporting_family"] if k in fixes else r["family"]
        split_groups[key].add(r["split"])
    audit=json.loads((HERE/"audit.json").read_text())
    expected=set(audit["added_evidence_ids"])
    batch=json.loads((HERE/"batch_review.json").read_text())
    changed=set()
    shared=[]
    for a,b in zip(before,after,strict=True):
        k=a["checkpoint_id"]
        assert b["checkpoint_id"]==k and canonical[k]["split"]=="train"
        assert b["crowd_probability"]==canonical[k]["crowd_probability"]
        for field in a.keys() - {"family","domain","messages","evidence_class"}:
            assert a[field]==b[field]
        assert [m["role"] for m in b["messages"]]==["system","user"]
        assert b["messages"][0]==a["messages"][0]
        if b["messages"]!=a["messages"]:
            changed.add(k)
            text=b["messages"][1]["content"]
            # Remove the new block, then compare all original prompt bytes.
            original,n=re.subn(r'Additional dated evidence:\n- [^\n]+\n\n(?=The crowd probability for Yes is )','',text)
            assert n==1 and original==a["messages"][1]["content"]
            expected_class = "hard_numbers"
            if k in batch and not batch[k]["hard_numbers"]:
                expected_class = "dated_fallback" if a["evidence_class"] == "neither" else a["evidence_class"]
            assert b["evidence_class"] == expected_class
        else:
            assert b["evidence_class"]==a["evidence_class"]
        assert (b["family"],b["domain"]) == ((fixes[k]["reporting_family"],fixes[k]["reporting_domain"]) if k in fixes else (a["family"],a["domain"]))
        if len(split_groups[b["family"]])>1:
            shared.append(k)
    assert changed==expected
    report=dict(input_sha256=hashlib.sha256(filename.read_bytes()).hexdigest(),
                training_records=len(after),changed_prompts=len(changed),identical_prompts=len(after)-len(changed),
                cross_split_families={f:sorted(v) for f,v in split_groups.items() if len(v)>1},
                train_ids_to_exclude_for_strict_family_holdout=shared)
    (HERE/"verification.json").write_text(json.dumps(report,indent=2)+"\n")
    print(report)

if __name__=="__main__":
    verify(Path(sys.argv[1]))
