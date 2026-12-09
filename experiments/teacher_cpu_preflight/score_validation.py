"""Score checkpoint_id/probability JSONL against the frozen validation roster, or replay the crowd."""
import argparse
import gzip
import json
import math
from pathlib import Path
from build import HERE, rows
from replay import paired


def score(roster, predictions, labels):
    expected = {r["checkpoint_id"]: r for r in roster}
    seen = set()
    records = []
    invalid = []
    for prediction in predictions:
        key = prediction["checkpoint_id"]
        if key not in expected or key in seen:
            raise ValueError(f"Unexpected or repeated checkpoint {key}")
        seen.add(key)
        p = prediction["probability"]
        if type(p) not in (float, int) or not math.isfinite(p) or not 0 <= p <= 1:
            invalid.append(key)
            continue
        r = expected[key]
        records.append((r["family"], r["crowd_probability"], p, labels[r["event_key"]]))
    return dict(expected=len(expected), scored=len(records), missing=sorted(expected.keys()-seen),
                invalid=invalid, paired=paired(records) if records else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("--predictions", type=Path)
    args = parser.parse_args()
    roster = [r for r in map(json.loads,gzip.open(HERE/"inputs.jsonl.gz","rt")) if r["split"]=="validation"]
    labels = {r["event_key"]: r["label"] for r in json.loads((args.dataset/"simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json").read_text())}
    for name in ("expansion","validation_extension"):
        path = args.dataset/f"multi_checkpoint_v1/{name}_labels_DO_NOT_PROMPT.json"
        for key,v in json.loads(path.read_text()).items():
            labels[key]=float(v["outcome_prices"][v["outcomes"].index("Yes")])
    if args.predictions:
        report = score(roster,rows(args.predictions),labels)
    else:
        predictions = [dict(checkpoint_id=r["checkpoint_id"],probability=r["crowd_probability"]) for r in roster]
        report = score(roster,predictions,labels)
        assert report["scored"]==499 and all(x["gain"]==0 and x["interval"]==[0,0] for x in report["paired"].values())
        check = score(roster,[dict(predictions[0],probability=None),*predictions[2:]],labels)
        assert check["scored"]==497 and check["invalid"]==[predictions[0]["checkpoint_id"]] and check["missing"]==[predictions[1]["checkpoint_id"]]
        report["missing_invalid_smoke_test"] = dict(scored=497, missing=1, invalid=1)
    print(json.dumps(report,indent=2))
