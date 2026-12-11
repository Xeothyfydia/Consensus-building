"""Generate blinded teacher forecasts for the 64 frozen validation IDs."""
import argparse
import gzip
import json
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODEL = "Qwen/Qwen3.5-27B-FP8"
REV = "97f5941bf617e31c5e237364a8602ce3f03a551a"
CLOSE = "\n\nI have to give my final answer now.\n</think>\n\n"


def pilot_rows():
    ids = json.loads((HERE / "pilot_ids.json").read_text())
    with gzip.open(HERE / "inputs.jsonl.gz", "rt") as stream:
        rows = {r["checkpoint_id"]: r for r in map(json.loads, stream) if r["split"] == "validation"}
    assert len(ids) == len(set(ids)) == 64
    return [rows[k] for k in ids]


def main(out, rows=None, *, gpu_memory_utilization=0.85):
    from vllm import LLM, SamplingParams

    rows = pilot_rows() if rows is None else rows
    out.mkdir(parents=True, exist_ok=True)
    pending = []
    for row in rows:
        import hashlib
        path = out / (hashlib.sha256(row["checkpoint_id"].encode()).hexdigest() + ".json")
        if path.exists():
            record = json.loads(path.read_text())
            assert record["checkpoint_id"] == row["checkpoint_id"] and record["revision"] == REV
        else:
            pending.append((row, path))
    if not pending:
        return
    model = LLM(model=MODEL, revision=REV, seed=42, gpu_memory_utilization=gpu_memory_utilization,
                gdn_prefill_backend="triton",
                max_model_len=10240, max_num_seqs=16, limit_mm_per_prompt={"image": 0, "video": 0})
    tokenizer = model.get_tokenizer()
    first = SamplingParams(seed=42, temperature=0.6, top_p=0.95, top_k=20, max_tokens=4096)
    finish = SamplingParams(seed=42, temperature=0.6, top_p=0.95, top_k=20, max_tokens=512)
    pending.sort(key=lambda item: len(item[0]["messages"][-1]["content"]), reverse=True)
    start = 0
    while start < len(pending):
        batch = pending[start:start + (1 if start == 0 else 16)]
        prompts = [tokenizer.apply_chat_template(r["messages"], tokenize=False, add_generation_prompt=True,
                                                  enable_thinking=True) for r, _ in batch]
        outputs = [x.outputs[0] for x in model.generate(prompts, first)]
        for (row, path), prompt, result in zip(batch, prompts, outputs, strict=True):
            text = result.text
            forced = result.finish_reason == "length"
            if forced:
                if "</think>" not in text:
                    text += CLOSE
                text += model.generate([prompt + text], finish)[0].outputs[0].text
            answer = text.rpartition("</think>")[2].strip() if "</think>" in text else ""
            match = re.fullmatch(r"RATIONALE:\s*(.+?)\s*PROBABILITY:\s*(0(?:\.\d+)?|1(?:\.0+)?|\.\d+)", answer, re.S|re.I)
            record = dict(checkpoint_id=row["checkpoint_id"], revision=REV, forced=forced,
                          probability=float(match[2]) if match else None, answer=answer,
                          error=None if match else "invalid_final_answer")
            if not match and start == 0:
                raise RuntimeError("Pilot startup sample failed final-answer parsing: " + repr(answer[-500:]))
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(record) + "\n")
            os.replace(tmp, path)
        start += len(batch)
        print(f"{len(rows)-len(pending)+start}/{len(rows)} saved", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    main(parser.parse_args().output)
