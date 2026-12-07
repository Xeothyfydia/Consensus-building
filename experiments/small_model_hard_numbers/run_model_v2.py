"""Second run of the small-model test (Dec 4 2026), fixing the token-cap problem of run_model.py.

In the first run most answers hit the 6,144-token cap while still thinking (with hard numbers: 2B 1,097 of 1,100,
4B 986, 9B 853), and the parser then read a draft PROBABILITY line from the unfinished thinking. Two fixes:

  --mode budget   thinking with a budget: generate up to --budget tokens; if the model is still thinking, close
                  its thinking with a fixed sentence and let it write the answer (up to --answer-tokens). If it
                  finished thinking but the answer was cut, let it continue the answer. Every sample ends in a
                  real answer; samples that needed the push are marked "forced".
  --mode nothink  thinking off: the model writes the RATIONALE and PROBABILITY directly.

Same rows, prompts, sampling and revision pin as run_model.py. Writes outputs_v2/<model>__<mode>/.
    python run_model_v2.py --model Qwen/Qwen3.5-4B --mode budget
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

os.environ.setdefault("SETUPTOOLS_USE_DISTUTILS", "local")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import prompts  # noqa: E402
from run_model import ARMS, PIN_BEFORE, pinned_revision  # noqa: E402

CLOSE_THINKING = "\n\nI have to give my final answer now.\n</think>\n\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--mode", choices=("budget", "nothink"), required=True)
    ap.add_argument("--k", type=int, default=2)
    ap.add_argument("--budget", type=int, default=4096, help="thinking tokens before the answer is forced")
    ap.add_argument("--answer-tokens", type=int, default=512)
    ap.add_argument("--chunk", type=int, default=64)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--gpu-mem", type=float, default=0.90)
    ap.add_argument("--inputs", type=Path, default=HERE / "inputs.jsonl")
    ap.add_argument("--output-root", type=Path, default=HERE / "outputs_v2")
    args = ap.parse_args()
    if args.inputs.resolve() != (HERE / "inputs.jsonl").resolve() and args.output_root.resolve() == (HERE / "outputs_v2").resolve():
        ap.error("Choose a separate --output-root for a new input set")

    rows = [json.loads(l) for l in args.inputs.read_text(encoding="utf-8").splitlines() if l.strip()]
    rows.sort(key=lambda r: r["id"])
    if args.limit:
        rows = rows[:args.limit]
    out_dir = args.output_root / f"{args.model.split('/')[-1]}__{args.mode}"
    out_dir.mkdir(parents=True, exist_ok=True)
    fpath, tpath = out_dir / "forecasts.jsonl", out_dir / "thinking.jsonl"
    done = set()
    if fpath.exists():
        for line in fpath.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            done.add((r["id"], r["arm"]))
    todo = [r for r in rows if any((r["id"], a) not in done for a in ARMS)]
    print(f"{args.model} {args.mode}: {len(rows)} rows, {len(rows) - len(todo)} done, {len(todo)} to go", flush=True)
    if not todo:
        return

    import torch
    from vllm import LLM, SamplingParams
    revision, rev_date, pinned = pinned_revision(args.model)
    print(f"revision {revision[:10]} published {rev_date}" + ("" if pinned else f" (none before {PIN_BEFORE})"), flush=True)
    thinking = args.mode == "budget"
    first_cap = args.budget if thinking else args.answer_tokens
    info = {"model": args.model, "mode": args.mode, "revision": revision, "revision_date": rev_date, "k": args.k,
            "budget": args.budget if thinking else 0, "answer_tokens": args.answer_tokens,
            "max_new_tokens": first_cap + (args.answer_tokens if thinking else 0), "thinking": thinking,
            "temperature": 0.6, "top_p": 0.95, "top_k": 20, "seed": 42,
            "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "gpu": torch.cuda.get_device_name()}
    (out_dir / "run_info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")

    llm_args = dict(model=args.model, revision=revision, max_model_len=first_cap + args.answer_tokens + 5120,
                    gpu_memory_utilization=args.gpu_mem, enable_prefix_caching=False, seed=42, max_num_seqs=128,
                    compilation_config={"mode": 0, "cudagraph_mode": "FULL_DECODE_ONLY",
                                        "cudagraph_capture_sizes": [1, 2, 4, 8, 16, 24, 32, 48, 64, 96, 128]})
    try:
        llm = LLM(**llm_args, limit_mm_per_prompt={"image": 0, "video": 0})
    except (TypeError, ValueError) as exc:
        print("Loading without the image limit:", exc, flush=True)
        llm = LLM(**llm_args)
    tok = llm.get_tokenizer()
    first = SamplingParams(n=args.k, temperature=0.6, top_p=0.95, top_k=20, max_tokens=first_cap)
    finish = SamplingParams(n=1, temperature=0.6, top_p=0.95, top_k=20, max_tokens=args.answer_tokens)

    def prompt_text(row, arm):
        return tok.apply_chat_template(prompts.messages(row, arm), tokenize=False, add_generation_prompt=True,
                                       enable_thinking=thinking)

    started, new_tokens, finished = time.time(), 0, 0
    for start in range(0, len(todo), args.chunk):
        chunk = todo[start:start + args.chunk]
        jobs = [(r, a) for r in chunk for a in ARMS if (r["id"], a) not in done]
        texts = [prompt_text(r, a) for r, a in jobs]
        outs = llm.generate(texts, first, use_tqdm=False)
        # second pass: every sample that hit the cap gets its answer finished
        samples = [[{"text": o.text, "tokens": len(o.token_ids), "forced": False, "length": o.finish_reason == "length"}
                    for o in out.outputs] for out in outs]
        pending = []
        for j, ss in enumerate(samples):
            for s in ss:
                if s["length"]:
                    if thinking and "</think>" not in s["text"]:
                        s["text"] += CLOSE_THINKING
                    s["forced"] = True
                    pending.append((j, s))
        if pending:
            more = llm.generate([texts[j] + s["text"] for j, s in pending], finish, use_tqdm=False)
            for (j, s), o in zip(pending, more):
                s["text"] += o.outputs[0].text
                s["tokens"] += len(o.outputs[0].token_ids)
                s["length"] = o.outputs[0].finish_reason == "length"
        with fpath.open("a", encoding="utf-8") as fh, tpath.open("a", encoding="utf-8") as th:
            for (row, arm), ss in zip(jobs, samples):
                rec, thoughts = [], []
                for s in ss:
                    text = s["text"] if not thinking or "</think>" in s["text"] else s["text"] + CLOSE_THINKING
                    p = prompts.parse_answer(text if not thinking else "<think>" + text)
                    if p["error"] and s["length"]:
                        p["error"] = "cut_off"
                    new_tokens += s["tokens"]
                    rec.append({"probability": p["probability"], "rationale": p["rationale"], "error": p["error"],
                                "tokens": s["tokens"], "forced": s["forced"]})
                    thoughts.append(p["thinking"])
                fh.write(json.dumps({"id": row["id"], "arm": arm, "crowd": row["crowd_probability_yes"],
                                     "samples": rec}, ensure_ascii=False) + "\n")
                th.write(json.dumps({"id": row["id"], "arm": arm, "thinking": thoughts}, ensure_ascii=False) + "\n")
        finished += len(chunk)
        elapsed = time.time() - started
        print(f"  {len(rows) - len(todo) + finished}/{len(rows)} rows | {new_tokens / elapsed:.0f} tokens/s | "
              f"about {(len(todo) - finished) * elapsed / finished / 60:.0f} min left", flush=True)
    info["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    (out_dir / "run_info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print("done", flush=True)


if __name__ == "__main__":
    main()
