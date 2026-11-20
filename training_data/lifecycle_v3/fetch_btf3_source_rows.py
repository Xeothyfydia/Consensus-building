#!/usr/bin/env python3
"""Retrieve exact BTF-3 records from Hugging Face dataset-server without mixing outcomes into prompts.

Uses only Python stdlib. Dataset-server split/config must be supplied explicitly because
the upstream dataset layout may change. No automatic training approval or source claims.
"""
import argparse
import json
import pathlib
import urllib.parse
import urllib.request

BASE = "https://datasets-server.huggingface.co"
TARGETS = [
    "bc22ea66-ffbb-5ada-b4f3-bcb1d807a21a",
    "c7840c6b-b160-5789-9ad7-ec52fddb8840",
    "9342a658-b8b5-5030-8f7b-9112c25ea8bd",
]
# Treat original row as potentially outcome-contaminated. No source row is a model input.
OUTCOME_HINTS = ("resolution", "outcome", "answer", "label", "ground_truth", "resolved")

def get_json(path, params):
    url = BASE + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "forecast-dataset-audit/1.0"})
    with urllib.request.urlopen(req, timeout=40) as response:
        return json.load(response)

def collect(config, split, targets, page_size=100):
    found = {}
    offset = 0
    while True:
        data = get_json("/rows", {"dataset": "futuresearch-ai/BTF-3", "config": config,
                                  "split": split, "offset": offset, "length": page_size})
        rows = data.get("rows", [])
        for entry in rows:
            row = entry.get("row", {})
            if not isinstance(row, dict):
                continue
            # Match only explicit ID-like fields; do not match arbitrary article text.
            identifiers = [str(v).lower() for k, v in row.items()
                           if k.lower() in ("id", "question_id", "uuid", "event_id")]
            for target in targets:
                if target.lower() in identifiers:
                    found[target] = {"row": row, "row_idx": entry.get("row_idx"),
                                     "config": config, "split": split}
        offset += len(rows)
        total = data.get("num_rows_total")
        if not rows or (isinstance(total, int) and offset >= total):
            break
    return found

def write_outputs(records, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)
    for target, record in records.items():
        # Raw upstream rows may include outcomes: restricted to audit files.
        path = output_dir / (target + ".SOURCE_ROW_DO_NOT_PROMPT.json")
        path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        keys = list(record["row"])
        manifest = {"event_id": target, "source": "futuresearch-ai/BTF-3",
                    "config": record["config"], "split": record["split"],
                    "row_idx": record["row_idx"], "available_fields": keys,
                    "outcome_like_fields": [k for k in keys if any(x in k.lower() for x in OUTCOME_HINTS)],
                    "independent_resolution_verified": False,
                    "expert_arguments_verified": False,
                    "checkpoint_cutoffs_verified": False,
                    "training_ready": False}
        (output_dir / (target + ".REVIEW_MANIFEST.json")).write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True, help="Config from upstream dataset viewer")
    p.add_argument("--split", required=True, help="Split from upstream dataset viewer")
    p.add_argument("--output-dir", default="work/btf3_source_rows")
    p.add_argument("--ids", nargs="+", default=TARGETS)
    args = p.parse_args()
    found = collect(args.config, args.split, args.ids)
    write_outputs(found, pathlib.Path(args.output_dir))
    print(json.dumps({"found": sorted(found), "missing": sorted(set(args.ids) - set(found)),
                      "output_dir": args.output_dir}, indent=2))
    if set(args.ids) - set(found):
        raise SystemExit("Some IDs not found; check split/config and identifier field names.")

if __name__ == "__main__":
    main()
