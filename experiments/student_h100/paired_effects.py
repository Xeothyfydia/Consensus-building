"""Experiment 1. CPU-only paired family bootstrap of jobs 784 and 785."""
import json
import re

import numpy as np

from sensitivity import DEST, cohorts
from validate import DATA, HERE, OUT, load_rows, save


def read_arm(path, model, group):
    result = {}
    for i in range(0, len(group), 16):
        file = path / f"{model}-{i}.json"
        items = json.loads(file.read_text())
        if [x["id"] for x in items] != [r["checkpoint_id"] for r in group[i:i+16]]:
            raise ValueError(f"Unexpected checkpoint IDs in {file}")
        for item in items:
            p = item["probability"]
            if p is not None and (type(p) not in (float, int) or not 0 <= p <= 1):
                raise ValueError(f"Invalid probability in {file}")
            result[item["id"]] = p
    return result


def effects(rows, model, expected):
    original = read_arm(OUT, model, rows)
    labels = json.loads((HERE / "validation_labels_DO_NOT_PROMPT.json").read_text())
    arms = {arm: read_arm(DEST / arm, model, group) for arm, group in cohorts(rows).items()}
    for arm, values in arms.items():
        if sum(p is not None for p in values.values()) != expected[arm+"_parsed"]:
            raise ValueError(f"Parse count mismatch for {model} {arm}")
    gain, response = {}, {}
    for row in rows:
        key = row["checkpoint_id"]
        if key in arms["remove"]:
            y = labels[row["event_key"]]
            a, b = arms["remove"][key], original[key]
            a, b = [row["crowd_probability"] if p is None else p for p in (a,b)]
            gain[key] = (a-y)**2 - (b-y)**2
        up, down = arms["up"][key], arms["down"][key]
        if up is not None and down is not None:
            p = float(re.search(r"The crowd probability for Yes is (0\.\d+)",
                                row["messages"][1]["content"])[1])
            response[key] = (up-down)/(min(1., p+.05)-max(0., p-.05))
    return {"gain_from_numbers": gain, "quote_response": response}


def bootstrap(values, families):
    keys = sorted(values)
    unique, idx = np.unique([families[k] for k in keys], return_inverse=True)
    n = len(unique)
    totals = np.bincount(idx, weights=[values[k] for k in keys])
    sizes = np.bincount(idx)
    draws = np.random.default_rng(42).multinomial(n, np.full(n, 1/n), size=10000)
    result = dict(pairs=len(keys), families=n)
    for unit, x, w in (("checkpoint", totals, sizes), ("family", totals/sizes, np.ones(n))):
        samples = (draws @ x)/(draws @ w)
        result[unit] = [x.sum()/w.sum(), *np.quantile(samples, [.025, .975])]
    return result


def main():
    rows = load_rows(DATA / "inputs.jsonl.gz", "validation")
    families = {r["checkpoint_id"]:r["family"] for r in rows}
    if len(families) != 499 or len(rows) != 499:
        raise ValueError("Expected 499 unique validation IDs")
    reference = json.loads((HERE / "job785/summary.json").read_text())
    data = {}
    for model in ("base", "student"):
        data[model] = effects(rows, model, reference[model])
        for metric, values in data[model].items():
            replay = bootstrap(values, families)
            for field, value in replay.items():
                np.testing.assert_allclose(value, reference[model][metric][field],
                                           atol=1e-10, rtol=0, err_msg=f"{model} {metric} {field}")
    print("Job 785 parse counts, estimates and intervals reproduced.")
    report = {}
    for metric in data["base"]:
        a, b = data["base"][metric], data["student"][metric]
        common = a.keys() & b.keys()
        delta = {k:b[k]-a[k] for k in common}
        paired = bootstrap(delta, families)
        report[metric] = {"student_minus_base":paired, "unpaired":sorted(a.keys() ^ b.keys())}
        print(f"{metric}: {len(common)} matched IDs, {paired['families']} families")
        for model, values in (("base",a),("student",b)):
            report[metric][model] = bootstrap({k:values[k] for k in common}, families)
        for unit in ("checkpoint","family"):
            x, lo, hi = paired[unit]
            base, student = [report[metric][m][unit][0] for m in ("base","student")]
            print(f"{unit}: base {base:.6f}, student {student:.6f}, difference {x:+.6f} "
                  f"95% CI [{lo:+.6f}, {hi:+.6f}]")
    save(DEST / "paired-effects-v1.json", report)


if __name__ == "__main__":
    main()
