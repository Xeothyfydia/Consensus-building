"""Runs one Qwen model on all 550 rows in both arms (with and without hard numbers) with vLLM.

Run one model per process, so GPU memory is fully freed between models:
    python run_model.py --model Qwen/Qwen3.5-2B
Writes outputs/<model>/forecasts.jsonl (one line per row and arm, no thinking text), thinking.jsonl (the private
reasoning, large, not committed) and run_info.json. Rerunning resumes: rows already written are skipped.
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

os.environ.setdefault("SETUPTOOLS_USE_DISTUTILS", "local")  # vLLM on Python 3.12 (see setup_teacher_env.sh)
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import prompts  # noqa: E402

ARMS = ("with_hn", "no_hn")
PIN_BEFORE = "2026-03-16"  # same pin rule as the teacher run: last revision published before this date


def pinned_revision(repo):
    from huggingface_hub import HfApi
    commits = HfApi().list_repo_commits(repo)
    before = [c for c in commits if c.created_at.date().isoformat() < PIN_BEFORE]
    pick = max(before or commits, key=lambda c: c.created_at)
    return pick.commit_id, pick.created_at.date().isoformat(), bool(before)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--k", type=int, default=2, help="answers per row and arm, averaged in log-odds")
    ap.add_argument("--max-new-tokens", type=int, default=6144)
    ap.add_argument("--chunk", type=int, default=64, help="rows per save")
    ap.add_argument("--limit", type=int, default=0, help="only the first N rows (smoke test)")
    ap.add_argument("--thinking", type=int, default=1)
    ap.add_argument("--gpu-mem", type=float, default=0.90)
    args = ap.parse_args()

    rows = [json.loads(l) for l in (HERE / "inputs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    rows.sort(key=lambda r: r["id"])
    if args.limit:
        rows = rows[:args.limit]
    out_dir = HERE / "outputs" / args.model.split("/")[-1]
    out_dir.mkdir(parents=True, exist_ok=True)
    fpath, tpath = out_dir / "forecasts.jsonl", out_dir / "thinking.jsonl"
    done = set()
    if fpath.exists():
        for line in fpath.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except ValueError:  # a line cut off by an interrupted run: that row is redone
                continue
            done.add((r["id"], r["arm"]))
    todo = [r for r in rows if any((r["id"], a) not in done for a in ARMS)]
    print(f"{args.model}: {len(rows)} rows, {len(rows) - len(todo)} done, {len(todo)} to go", flush=True)
    if not todo:
        return

    import torch
    from vllm import LLM, SamplingParams
    revision, rev_date, pinned = pinned_revision(args.model)
    print(f"revision {revision[:10]} published {rev_date}" + ("" if pinned else f" (none before {PIN_BEFORE})"), flush=True)
    info = {"model": args.model, "revision": revision, "revision_date": rev_date, "k": args.k,
            "max_new_tokens": args.max_new_tokens, "thinking": bool(args.thinking),
            "temperature": 0.6, "top_p": 0.95, "top_k": 20, "seed": 42,
            "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "gpu": torch.cuda.get_device_name()}
    (out_dir / "run_info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")

    # 8 GB container RAM: skip torch.compile (mode 0) but keep CUDA graphs for decoding (see teacher REPORT.md).
    llm_args = dict(model=args.model, revision=revision, max_model_len=args.max_new_tokens + 5120,
                    gpu_memory_utilization=args.gpu_mem, enable_prefix_caching=False, seed=42, max_num_seqs=128,
                    compilation_config={"mode": 0, "cudagraph_mode": "FULL_DECODE_ONLY",
                                        "cudagraph_capture_sizes": [1, 2, 4, 8, 16, 24, 32, 48, 64, 96, 128]})
    try:  # the Qwen3.5 checkpoints include a vision tower; no images are used
        llm = LLM(**llm_args, limit_mm_per_prompt={"image": 0, "video": 0})
    except (TypeError, ValueError) as exc:
        print("Loading without the image limit:", exc, flush=True)
        llm = LLM(**llm_args)
    sampling = SamplingParams(n=args.k, temperature=0.6, top_p=0.95, top_k=20, max_tokens=args.max_new_tokens)

    started, new_tokens, finished = time.time(), 0, 0
    for start in range(0, len(todo), args.chunk):
        chunk = todo[start:start + args.chunk]
        jobs = [(r, a) for r in chunk for a in ARMS if (r["id"], a) not in done]
        outputs = llm.chat([prompts.messages(r, a) for r, a in jobs], sampling, use_tqdm=False,
                           chat_template_kwargs={"enable_thinking": bool(args.thinking)})
        with fpath.open("a", encoding="utf-8") as fh, tpath.open("a", encoding="utf-8") as th:
            for (row, arm), out in zip(jobs, outputs):
                samples, thinking = [], []
                for o in out.outputs:
                    p = prompts.parse_answer(o.text)
                    if o.finish_reason == "length" and p["error"] is not None:
                        p["error"] = "cut_off"
                    new_tokens += len(o.token_ids)
                    samples.append({"probability": p["probability"], "rationale": p["rationale"],
                                    "error": p["error"], "tokens": len(o.token_ids)})
                    thinking.append(p["thinking"])
                fh.write(json.dumps({"id": row["id"], "arm": arm, "crowd": row["crowd_probability_yes"],
                                     "samples": samples}, ensure_ascii=False) + "\n")
                th.write(json.dumps({"id": row["id"], "arm": arm, "thinking": thinking}, ensure_ascii=False) + "\n")
        finished += len(chunk)
        elapsed = time.time() - started
        print(f"  {len(rows) - len(todo) + finished}/{len(rows)} rows | {new_tokens / elapsed:.0f} tokens/s | "
              f"about {(len(todo) - finished) * elapsed / finished / 60:.0f} min left", flush=True)
    info["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    (out_dir / "run_info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8")
    print("done", flush=True)


if __name__ == "__main__":
    main()
