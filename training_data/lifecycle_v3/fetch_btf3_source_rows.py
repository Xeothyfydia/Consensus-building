#!/usr/bin/env python3
"""Extract exact BTF-3 binary question records using Hugging Face datasets.

Raw rows may contain answers and resolution explanations: write ONLY to audit storage,
never to training prompts. This program does not independently verify labels.
Requires: pip install datasets
"""
import argparse
import json
from pathlib import Path

TARGETS = (
    "bc22ea66-ffbb-5ada-b4f3-bcb1d807a21a",
    "c7840c6b-b160-5789-9ad7-ec52fddb8840",
    "9342a658-b8b5-5030-8f7b-9112c25ea8bd",
)
ID_KEYS = ("id", "question_id", "uuid", "event_id")
OUTCOME_HINTS = ("resolution", "outcome", "answer", "label", "ground_truth", "resolved")

def matches(row, target):
    for key, value in row.items():
        if key.lower() in ID_KEYS and str(value).lower() in (target.lower(), "btf3:" + target.lower()):
            return True
    return False

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ids", nargs="+", default=list(TARGETS))
    parser.add_argument("--output-dir", default="work/btf3_source_rows")
    args = parser.parse_args()
    try:
        from datasets import load_dataset
    except ImportError as exc:
        raise SystemExit("Install dependency first: pip install datasets") from exc

    # Exact user-provided official access method; inspect all available splits.
    ds = load_dataset("futuresearch-ai/BTF-3", "binary")
    splits = ds.items() if hasattr(ds, "items") else [("train", ds)]
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    found = {}
    seen_fields = set()
    for split_name, split in splits:
        for index, row in enumerate(split):
            seen_fields.update(row.keys())
            for target in args.ids:
                if target not in found and matches(row, target):
                    found[target] = (split_name, index, row)
    for target, (split_name, index, row) in found.items():
        record = {"source_dataset": "futuresearch-ai/BTF-3", "config": "binary",
                  "split": split_name, "row_index": index, "row": row}
        (output / (target + ".SOURCE_ROW_DO_NOT_PROMPT.json")).write_text(
            json.dumps(record, ensure_ascii=False, indent=2, default=str) + "\n", encoding="utf-8")
        manifest = {"event_id": target, "split": split_name, "row_index": index,
                    "fields": sorted(row), "outcome_like_fields": sorted(
                        k for k in row if any(h in k.lower() for h in OUTCOME_HINTS)),
                    "independent_resolution_verified": False,
                    "expert_arguments_verified": False,
                    "checkpoint_cutoffs_verified": False,
                    "training_ready": False}
        (output / (target + ".REVIEW_MANIFEST.json")).write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"found": sorted(found), "missing": sorted(set(args.ids) - set(found)),
                      "available_fields": sorted(seen_fields), "output_dir": str(output)}, indent=2))
    if set(args.ids) - set(found):
        raise SystemExit("Missing target IDs. Inspect available_fields and original identifier schema.")

if __name__ == "__main__":
    main()
