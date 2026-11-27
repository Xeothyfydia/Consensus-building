"""Summarize completed blind rationale grades without running model inference."""

import argparse
import json
from pathlib import Path

AXES = ("evidence_accuracy", "relevance", "counterevidence", "adjustment_support")


def graded_summary(summary, template, key, grades):
    expected = {row["review_id"] for row in template}
    submitted = {review_id for review_id, entry in key.items() if entry["has_rationale"]}
    if len(expected) != len(template) or expected != submitted:
        raise ValueError("Template and submitted review IDs differ")
    if len(grades) != len(expected) or {row["review_id"] for row in grades} != expected:
        raise ValueError("Grades must cover every submitted review ID exactly once")
    if any(entry["arm"] not in summary["arms"] for entry in key.values()):
        raise ValueError("Review key contains an unknown model arm")

    grouped = {arm: [] for arm in summary["arms"]}
    unsupported = dict.fromkeys(grouped, 0)
    for row in grades:
        if set(row) != {"review_id", *AXES}:
            raise ValueError(f"Unexpected fields for {row['review_id']}")
        scores = [row[name] for name in AXES]
        if any(type(score) is not int or not 0 <= score <= 2 for score in scores):
            raise ValueError(f"Invalid rubric score for {row['review_id']}")
        entry = key[row["review_id"]]
        grouped[entry["arm"]].append(sum(scores))
        unsupported[entry["arm"]] += int(entry["max_shift"] and row["adjustment_support"] == 0)

    arms = {}
    for arm, prior in summary["arms"].items():
        totals = grouped[arm]
        count = sum(entry["arm"] == arm for entry in key.values())
        if len(totals) != prior["usable"] or count != prior["total"] or not count:
            raise ValueError(f"Review counts disagree with the forecast summary for {arm}")
        arms[arm] = {
            **prior,
            "missing": count - len(totals),
            "mean_usable_grade": sum(totals) / len(totals) if totals else None,
            "mean_all_questions_grade": sum(totals) / count,
            "usable_grade_bands": {
                "0-3": sum(v <= 3 for v in totals),
                "4-6": sum(4 <= v <= 6 for v in totals),
                "7-8": sum(v >= 7 for v in totals),
            },
            "unsupported_max_size_shifts": unsupported[arm],
        }
    return {**summary, "arms": arms}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--summary", default="supplemental_holdout_summary.json")
    parser.add_argument("--output", default="supplemental_holdout_graded_summary.json")
    args = parser.parse_args()

    def read(name):
        return json.loads((args.run_dir / name).read_text(encoding="utf-8"))

    report = graded_summary(
        read(args.summary),
        read("holdout_grade_template.json"),
        read("holdout_review_key.json"),
        read("holdout_grades.json"),
    )
    output = args.run_dir / args.output
    output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
