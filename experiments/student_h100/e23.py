"""Validation E23. Does providing hard numbers change quote sensitivity?"""
import argparse
import hashlib
import json
import os
import re
from pathlib import Path

import numpy as np

import paired_effects as paired
import sensitivity as s
import validate as v
from e40 import HASHES

OUT = v.ROOT / "e23-2b-v1"
MODELS = ("base", "student")
QUOTE = re.compile(r"(?:the crowd probability is |The crowd probability for Yes is )(\d\.\d+)")


def prepare():
    rows = v.load_rows(v.DATA / "inputs.jsonl.gz", "validation")
    assert len(rows) == len({r["checkpoint_id"] for r in rows}) == 499
    hard = s.cohorts(rows)["remove"]
    removed = s.variant(hard, "remove")
    cells = {arm: s.variant(removed, arm) for arm in ("up", "down")}
    spans = {}
    for i, row in enumerate(hard):
        original = row["messages"][1]["content"]
        p, repeat = QUOTE.findall(original)
        assert p == repeat
        values = []
        for arm, sign in (("up", 1), ("down", -1)):
            text = cells[arm][i]["messages"][1]["content"]
            q = format(min(1., max(0., float(p) + sign * .05)), ".3f")
            assert QUOTE.findall(text) == [q, q]
            assert text.count("[No data supplied.]") == 1
            assert QUOTE.sub("", text) == QUOTE.sub("", removed[i]["messages"][1]["content"])
            values.append(float(q))
        spans[row["checkpoint_id"]] = values[0] - values[1]
    assert len(spans) == 462 and min(spans.values()) > 0
    print("Verified 462 validation IDs, both quote mentions and clipping, 1848 forecasts")
    return rows, cells, spans


def digest(inputs, paths=()):
    h = hashlib.sha256(json.dumps(inputs).encode())
    for path in paths:
        h.update(path.read_bytes())
    return h.hexdigest()


def replay(rows):
    """Verify frozen packet, adapter and source hashes and reproduce both E01 marginals."""
    files = [v.ADAPTER / name for name in ("adapter_model.safetensors", "adapter_config.json")]
    for path in files:
        assert hashlib.sha256(path.read_bytes()).hexdigest() == HASHES[path.name], path
    config = dict(revision=v.REV, sha256=digest(rows, [Path(v.__file__), *files]))
    assert json.loads((paired.OUT / "manifest.json").read_text()) == config, "job 784"
    for arm, group in s.cohorts(rows).items():
        expected = digest(s.variant(group, arm), [*files, Path(s.__file__), Path(v.__file__)])
        assert json.loads((s.DEST / arm / "manifest.json").read_text()) == expected, arm

    ref = json.loads((v.HERE / "job785/summary.json").read_text())
    families = {r["checkpoint_id"]: r["family"] for r in rows}
    old = {}
    for model in MODELS:
        for metric, values in paired.effects(rows, model, ref[model]).items():
            for key, result in paired.bootstrap(values, families).items():
                np.testing.assert_allclose(result, ref[model][metric][key], atol=1e-10, rtol=0)
        for arm in ("up", "down"):
            old[model, arm] = paired.read_arm(s.DEST / arm, model, rows)
    print("Jobs 784/785 verified and paired_effects marginal intervals reproduced")
    return old


def score(rows, spans, old, new):
    families = {r["checkpoint_id"]: r["family"] for r in rows}
    failures = {f"{name}_{model}_{arm}": sorted(k for k in spans if data[model, arm][k] is None)
                for name, data in (("with", old), ("without", new))
                for model in MODELS for arm in ("up", "down")}
    ids = sorted(set(spans).difference(*failures.values()))
    if not ids:
        raise ValueError("No common valid quote pairs")
    estimates = {}
    for model in MODELS:
        for name, data in (("with", old), ("without", new)):
            estimates[f"{model}_{name}"] = {
                k: (data[model, "up"][k] - data[model, "down"][k]) / spans[k] for k in ids}
        estimates[f"{model}_change"] = {
            k: estimates[f"{model}_with"][k] - estimates[f"{model}_without"][k] for k in ids}
    estimates["student_minus_base_change"] = {
        k: estimates["student_change"][k] - estimates["base_change"][k] for k in ids}
    # Same sorted IDs, families and seed for every contrast. Difference before resampling.
    return dict(eligible=len(spans), common_valid_ids=ids, parse_exclusions=failures,
                change="response with numbers minus response without numbers",
                bootstrap="10000 whole-family draws, seed 42, estimate and 95% percentile bounds",
                estimates={key: paired.bootstrap(x, families) for key, x in estimates.items()})


def main():
    if not __debug__:
        raise RuntimeError("Run without Python optimization so validation checks are enabled")
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("check", "preflight", "run"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    rows, cells, spans = prepare()
    if args.check:
        return
    from huggingface_hub import snapshot_download
    snapshot = Path(snapshot_download(v.MODEL, revision=v.REV, local_files_only=True))
    assert (snapshot / "config.json").is_file() and any(snapshot.glob("*.safetensors"))
    old = replay(rows)
    manifest = dict(model=v.MODEL, revision=v.REV, adapter=HASHES,
                    packets=digest(cells), reference=digest(list(old.values())),
                    code=digest([], [Path(p) for p in (__file__, paired.__file__, s.__file__,
                                                      v.__file__, v.HERE / "train.py")]))
    path = OUT / "manifest.json"
    if (OUT / "scores.json").exists():
        raise FileExistsError("E23 already scored")
    if path.exists():
        assert json.loads(path.read_text()) == manifest, "E23 manifest mismatch"
    elif OUT.exists():
        raise FileExistsError("E23 directory without manifest")
    if args.preflight:
        print("E23 preflight passed")
        return
    if not os.getenv("SLURM_JOB_ID"):
        raise RuntimeError("Submit through Slurm")
    import torch
    assert torch.cuda.device_count() == 1 and "H100" in torch.cuda.get_device_name()
    if not path.exists():
        OUT.mkdir()
        v.save(path, manifest)
    new = {}
    for arm, inputs in cells.items():
        v.OUT = OUT / arm
        v.OUT.mkdir(exist_ok=True)
        for _, item in v.generate(inputs):
            assert item["probability"] == v.parse(item["answer"], not item["cutoff"])
        for model in MODELS:
            new[model, arm] = paired.read_arm(v.OUT, model, inputs)
    report = score(rows, spans, old, new)
    v.save(OUT / "scores.json", report)
    print(json.dumps({k: x for k, x in report.items() if k != "common_valid_ids"}, indent=2))
    print("Saved", OUT / "scores.json")


if __name__ == "__main__":
    main()
