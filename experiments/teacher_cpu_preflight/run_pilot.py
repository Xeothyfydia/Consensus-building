"""Generate the frozen pilot on vLLM, or exercise its persistence path with saved CPU answers."""
import argparse
import fcntl
import gzip
import hashlib
import json
import os
from pathlib import Path

from build import HERE, ROOT, rows
from replay import final_probability

MODEL = "Qwen/Qwen3.5-27B-FP8"
REV = "97f5941bf617e31c5e237364a8602ce3f03a551a"
BATCH = 4


def gpu_batches():
    from vllm import LLM, SamplingParams
    model = LLM(model=MODEL, revision=REV, tokenizer_revision=REV, max_model_len=9728,
                max_num_seqs=BATCH, seed=42, limit_mm_per_prompt={"image":0,"video":0})
    tokenizer = model.get_tokenizer()
    params = dict(temperature=.6, top_p=.95, top_k=20, skip_special_tokens=False)
    def generate(batch):
        prompts = [tokenizer.apply_chat_template(r["messages"], tokenize=False, add_generation_prompt=True,
                                                   enable_thinking=True) for r in batch]
        replies = model.generate(prompts, SamplingParams(max_tokens=4096, **params))
        answers = []
        for prompt, reply in zip(prompts,replies,strict=True):
            o = reply.outputs[0]
            text = o.text
            if o.finish_reason == "length":
                if "</think>" not in text:
                    text += "\n</think>\n\n"
                o = model.generate([prompt+text], SamplingParams(max_tokens=512, **params))[0].outputs[0]
                text += o.text
            text = text.removesuffix("<|im_end|>").strip()
            answers.append(text.rsplit("</think>",1)[1].strip() if "</think>" in text and o.finish_reason=="stop" else "")
        return answers
    return generate


def run(args):
    ids = json.loads((HERE/"pilot_ids.json").read_text())
    inputs = {r["checkpoint_id"]:r for r in map(json.loads,gzip.open(HERE/"inputs.jsonl.gz","rt")) if r["checkpoint_id"] in ids}
    assert len(inputs)==len(set(ids))==len(ids)==64
    mode = "cpu-replay" if args.replay else "27b"
    path = args.output/f"{mode}-forecasts.jsonl"
    fingerprint = hashlib.sha256(json.dumps([inputs[k]["messages"] for k in ids],ensure_ascii=False).encode()).hexdigest()
    saved = list(rows(path)) if path.exists() else []
    seen = {r["checkpoint_id"] for r in saved}
    if len(seen)!=len(saved) or not seen.issubset(ids) or any((r["revision"],r["input_digest"],r["mode"])!=(REV,fingerprint,mode) for r in saved):
        raise ValueError("Output does not match this pilot")
    todo = [k for k in ids[:args.limit] if k not in seen]
    if not todo:
        return
    if args.replay:
        history = {r["checkpoint_id"]:r["messages"][-1]["content"] for r in rows(ROOT/"training_data/multi_checkpoint_teacher/validation.jsonl")}
        def generate(batch):
            return [history[r["checkpoint_id"]] for r in batch]
    else:
        generate = gpu_batches()
    for i in range(0,len(todo),BATCH):
        keys = todo[i:i+BATCH]
        for k,answer in zip(keys,generate([inputs[k] for k in keys]),strict=True):
            p = final_probability(answer)
            saved.append(dict(checkpoint_id=k,mode=mode,revision=REV,input_digest=fingerprint,
                              final_answer=answer,probability=p,error=None if p is not None else "invalid_final_answer"))
        tmp = path.with_suffix(".tmp")
        with tmp.open("w") as out:
            for r in saved:
                out.write(json.dumps(r)+"\n")
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp,path)
        print(f"{len(saved)}/64 saved",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=HERE/"pilot_outputs")
    parser.add_argument("--limit",type=int,default=64,choices=range(1,65),metavar="1..64")
    parser.add_argument("--replay",action="store_true")
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    with (args.output/".pilot.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        run(args)
