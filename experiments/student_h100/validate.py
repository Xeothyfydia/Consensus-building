"""Frozen validation only. One greedy answer per arm, crowd fallback on failure."""
import hashlib
import json
import re
from contextlib import nullcontext
from pathlib import Path

import numpy as np
from train import DATA, HERE, MODEL, REV, TEACHER_REV, load_rows

ROOT = Path.home() / "forecast-results"
ADAPTER = ROOT / "codex-2b-adapter-v1"
OUT = ROOT / "paired-2b-validation-v1"


def save(path, obj):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False))
    tmp.replace(path)


def parse(answer, ended):
    match = re.search(r"(?m)^PROBABILITY:\s*(\d*\.?\d+)\s*\Z", answer)
    if ended and match and answer.count("PROBABILITY:") == 1:
        p = float(match[1])
        if 0 <= p <= 1:
            return p
    return None


def references(rows, directory):
    with (HERE.parent / "prophethacks_validation/predictions.jsonl").open() as f:
        records = list(map(json.loads, f))
    codex = {r["id"]: r for r in records}
    assert len(records) == len(codex) == len(rows) == 499
    assert set(codex) == {r["checkpoint_id"] for r in rows}
    result = {}
    for r in rows:
        key = r["checkpoint_id"]
        c = codex[key]
        assert c["crowd"] == r["crowd_probability"] and c["event"] == r["event_key"]
        assert 0 <= c["teacher"] <= 1
        path = directory / (hashlib.sha256(key.encode()).hexdigest() + ".json")
        t = json.loads(path.read_text())
        assert t["checkpoint_id"] == key and t["revision"] == TEACHER_REV
        p = t["probability"]
        valid = t["error"] is None and type(p) in (float, int) and 0 <= p <= 1
        result[key] = dict(crowd=c["crowd"], codex=c["teacher"], q27=p if valid else None)
    return result


def generate(rows, *, model_id=MODEL, revision=REV, adapter=None, out=None, batch_size=16):
    adapter = ADAPTER if adapter is None else adapter
    out = OUT if out is None else out
    import torch
    from peft import PeftModel
    from transformers import AutoModelForImageTextToText, AutoTokenizer

    tok = AutoTokenizer.from_pretrained(model_id, revision=revision, padding_side="left")
    base = AutoModelForImageTextToText.from_pretrained(model_id, revision=revision, dtype=torch.bfloat16)
    model = PeftModel.from_pretrained(base, adapter).to("cuda").eval()
    eos = base.generation_config.eos_token_id
    stops = set(eos if isinstance(eos, list) else [eos])
    for start in range(0, len(rows), batch_size):
        batch = rows[start:start+batch_size]
        prompts = [tok.apply_chat_template(r["messages"], tokenize=False,
                   enable_thinking=False, add_generation_prompt=True) for r in batch]
        inputs = tok(prompts, padding=True, add_special_tokens=False,
                     return_token_type_ids=False, return_tensors="pt").to("cuda")
        for arm in ("base", "student"):
            path = out / f"{arm}-{start}.json"
            if path.exists():
                records = json.loads(path.read_text())
            else:
                with torch.inference_mode(), (model.disable_adapter() if arm == "base" else nullcontext()):
                    seq = model.generate(**inputs, do_sample=False, max_new_tokens=512,
                                         pad_token_id=tok.pad_token_id)
                records = []
                for r, ids in zip(batch, seq[:, inputs.input_ids.shape[1]:].tolist()):
                    text = tok.decode(ids, skip_special_tokens=True)
                    ended = bool(stops.intersection(ids))
                    records.append(dict(id=r["checkpoint_id"], answer=text, cutoff=not ended,
                                        probability=parse(text, ended)))
                save(path, records)
            assert [x["id"] for x in records] == [r["checkpoint_id"] for r in batch]
            for item in records:
                yield arm, item
        print(f"{start+len(batch)}/{len(rows)} paired saved")


def score(rows, predictions):
    labels = json.loads((HERE / "validation_labels_DO_NOT_PROMPT.json").read_text())
    names = ["crowd", "codex", "q27", "base", "student"]
    report = {}
    for domain in ("all", "political", "nonpolitical"):
        subset = [r for r in rows if domain == "all" or r["domain"] == domain]
        preds = [predictions[r["checkpoint_id"]] for r in subset]
        losses = np.array([[( (p[k] if p[k] is not None else p["crowd"]) - labels[r["event_key"]])**2
                            for k in names] for r, p in zip(subset, preds)])
        families, idx = np.unique([r["family"] for r in subset], return_inverse=True)
        n = len(families)
        counts = np.bincount(idx)
        totals = np.zeros((n, len(names)))
        np.add.at(totals, idx, losses)
        draws = np.random.default_rng(42).multinomial(n, np.full(n, 1/n), size=10000)
        block = report[domain] = dict(checkpoints=len(subset), families=n,
            parsed={k: sum(p[k] is not None for p in preds) for k in names[2:]})
        for mode, values, weights in (("checkpoint", totals, counts),
                                      ("family", totals/counts[:, None], np.ones(n))):
            avg = values.sum(0)/weights.sum()
            boot = (draws @ values)/(draws @ weights)[:, None]
            gains = {}
            for j, name in enumerate(names[:-1]):
                gains[name] = [avg[j]-avg[-1], *np.quantile(boot[:, j]-boot[:, -1], [.025, .975])]
            block[mode] = dict(brier=dict(zip(names, avg)), student_gain_95=gains)
    return report


if __name__ == "__main__":
    rows = load_rows(DATA / "inputs.jsonl.gz", "validation")
    predictions = references(rows, ROOT / "27b-full-v1")
    OUT.mkdir(exist_ok=True)
    digest = hashlib.sha256(json.dumps(rows).encode())
    for file in (Path(__file__), ADAPTER/"adapter_model.safetensors", ADAPTER/"adapter_config.json"):
        digest.update(file.read_bytes())
    manifest = OUT / "manifest.json"
    config = dict(revision=REV, sha256=digest.hexdigest())
    if manifest.exists():
        assert json.loads(manifest.read_text()) == config
    else:
        save(manifest, config)
    for arm, item in generate(rows):
        predictions[item["id"]][arm] = item["probability"]
    report = score(rows, predictions)
    save(OUT / "scores.json", report)
    print(json.dumps(report, indent=2))
