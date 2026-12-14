"""Experiment 2: subgroup and leave-one-family-out sensitivity, CPU only."""
import csv
import json
from collections import defaultdict
from statistics import mean

import numpy as np
from paired_effects import DATA, DEST, HERE, bootstrap, effects, load_rows, save


def analyze(rows, base, student):
    families = {r["checkpoint_id"]: r["family"] for r in rows}
    common = base.keys() & student.keys()
    groups = defaultdict(set)
    by_family = defaultdict(set)
    for row in rows:
        k = row["checkpoint_id"]
        if k not in common:
            continue
        family = families[k]
        by_family[family].add(k)
        for name in ("all", row["domain"], "GDP" if "-gdp-" in family else "other than GDP",
                     row["evidence_class"]):
            groups[name].add(k)
        if family != "brazil-elections-2026":
            groups["without Brazil elections"].add(k)
    delta = {k:student[k]-base[k] for k in common}
    arms = {"base":base, "student":student, "difference":delta}
    result = {"groups":{}, "families":{}, "omitting":{}}
    for name, keys in groups.items():
        if name == "hard_numbers" and keys == common:
            continue
        group = result["groups"][name] = {}
        for arm, values in arms.items():
            stats = bootstrap({k:values[k] for k in keys}, families)
            if stats["families"] == 1:
                for unit in ("checkpoint","family"):
                    stats[unit][1:] = [None,None]
            group[arm] = stats
    for f, keys in by_family.items():
        result["families"][f] = dict(n=len(keys), **{
            arm:mean(values[k] for k in keys) for arm,values in arms.items()})
    for f, keys in by_family.items():
        kept = common - keys
        result["omitting"][f] = {arm:dict(
            checkpoint=mean(values[k] for k in kept),
            family=mean(v[arm] for name,v in result["families"].items() if name != f))
            for arm,values in arms.items()}
    return result


def verify(report):
    with (HERE/"job785/paired.csv").open() as stream:
        for row in csv.DictReader(stream):
            group = report[row["metric"]]["groups"]["all"]
            stats = group["difference"]
            unit = row["weight"]
            if (stats["pairs"],stats["families"]) != (int(row["pairs"]),int(row["families"])):
                raise ValueError("Pair or family count mismatch")
            actual = [group["base"][unit][0],group["student"][unit][0],*stats[unit]]
            expected = [float(row[k]) for k in ("base","student","difference","lo95","hi95")]
            np.testing.assert_allclose(actual,expected,atol=5.01e-7,rtol=0)


def main():
    rows = load_rows(DATA/"inputs.jsonl.gz","validation")
    ref = json.loads((HERE/"job785/summary.json").read_text())
    a,b = [effects(rows,m,ref[m]) for m in ("base","student")]
    report = {metric:analyze(rows,a[metric],b[metric]) for metric in a}
    verify(report)
    print("Experiment 1 verified. Differences are student minus base.")
    for metric, data in report.items():
        for unit in ("checkpoint","family"):
            print(metric,unit,"| pairs/families | base student difference [95% CI]")
            for name, group in data["groups"].items():
                d = group["difference"]
                x,lo,hi = d[unit]
                ci = "one family" if lo is None else f"[{lo:+.5f}, {hi:+.5f}]"
                print(f"{name} {d['pairs']}/{d['families']} {group['base'][unit][0]:+.5f} "
                      f"{group['student'][unit][0]:+.5f} {x:+.5f} {ci}")
            omitted = {f:v["difference"][unit] for f,v in data["omitting"].items()}
            for op in (min,max):
                key = op(omitted,key=omitted.get)
                print(f"{op.__name__} difference excluding {key}: {omitted[key]:+.5f}")
    save(DEST/"category-effects-v1.json",report)


if __name__ == "__main__":
    main()
