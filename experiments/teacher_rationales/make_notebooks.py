"""Writes the teacher-rationale notebooks from the cell sources below.

Run from the repository root:  python experiments/teacher_rationales/make_notebooks.py
Edit the cells here, not in the .ipynb files, so the notebooks stay reproducible.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(keepends=True)}


def write(path, cells, kernel_name, display_name):
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": display_name, "language": "python",
                                                      "name": kernel_name},
                                       "language_info": {"name": "python"}},
          "nbformat": 4, "nbformat_minor": 5}
    for i, cell in enumerate(nb["cells"]):
        cell["id"] = f"cell-{i:02d}"
    Path(path).write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", path)


SETUP = r'''
import sys, os, json, time, shutil
from datetime import datetime, timezone
from pathlib import Path

REPO_DIR = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
sys.path.insert(0, str(REPO_DIR / "experiments" / "teacher_rationales"))
import common  # shared prompt, parser and scoring
import numpy as np

DATA_DIR = REPO_DIR / "training_data" / "simple_forecasting_v1" / "verification"
splits, data_sha256 = common.load_splits(DATA_DIR)
domains = {
    "train": json.loads((DATA_DIR / "train_family_domains.json").read_text(encoding="utf-8"))["families"],
    "validation": json.loads((DATA_DIR / "validation_family_domains.json").read_text(encoding="utf-8"))["families"],
    "test": json.loads((DATA_DIR / "test_family_domains.json").read_text(encoding="utf-8"))["families"],
}
for name in common.SPLITS:
    print(f"{name}: {len(splits[name])} questions, {len({r['family'] for r in splits[name]})} families, sha256 {data_sha256[name][:12]}")
EARLIEST_CUTOFF = min(r["input"]["forecast_as_of_utc"] for rows in splits.values() for r in rows)[:10]
print("Earliest forecast date in any split:", EARLIEST_CUTOFF)
'''

TEACHER_CELLS = [
    md(r'''
# Teacher rationales: does a strong reasoning model beat the crowd? (JupyterLab)

This is step 1 of the teacher-rationale experiment (plan: `experiments/teacher_rationales/README.md`). A large open reasoning model (the **teacher**) reads each question, its resolution rules, the verified pre-forecast background and the crowd probability, thinks it through, and writes a short rationale and its own probability.

* **Part A (validation, ~15 to 30 min):** the teacher forecasts the 100 validation questions twice each. This is the go/no-go check: if a 27B reasoning model cannot beat the crowd on validation, a small student trained on its rationales is unlikely to.
* **Part B (train, ~1 to 2 h):** only if Part A looks promising, the teacher writes `K_SAMPLES` rationales for each of the 500 training questions. These are the student's training targets (step 2, `notebooks/train_student_on_rationales_jupyterlab.ipynb`).
* **Part C (test):** leave off until the final evaluation. It generates the teacher's test forecasts once, for the final comparison.

Outcomes are never put in a prompt. They are used only to score forecasts.

**Before running:** build the environment once from a terminal with `DATA_ROOT=/opt/teacher bash scripts/setup_teacher_env.sh`, then choose the kernel **Python 3.12 (teacher vLLM)** (Kernel > Change Kernel).
'''),
    code(r'''
# Checks the kernel, the GPU and the disk that will hold the model download.
import sys, os, shutil
# The server sets SETUPTOOLS_USE_DISTUTILS=stdlib, but Python 3.12 has no stdlib distutils, so vLLM's
# import of setuptools fails with "No module named 'distutils'". Use setuptools' own copy instead.
os.environ["SETUPTOOLS_USE_DISTUTILS"] = "local"
import torch, vllm
print("Python", sys.version.split()[0], "| torch", torch.__version__, "| vLLM", vllm.__version__)
assert torch.cuda.is_available(), "No GPU visible. Choose the kernel 'Python 3.12 (teacher vLLM)'."
free, total = torch.cuda.mem_get_info()
print(f"GPU: {torch.cuda.get_device_name()} | {free / 2**30:.1f} of {total / 2**30:.1f} GB free")
hf_home = os.environ.get("HF_HOME", "~/.cache/huggingface")
print("Model cache:", hf_home, "|", round(shutil.disk_usage(os.path.expanduser(hf_home)).free / 2**30), "GB free")
assert not os.path.expanduser(hf_home).startswith(os.path.expanduser("~")), \
    "The model cache is on the 5 GB home volume. Rerun scripts/setup_teacher_env.sh with DATA_ROOT=/opt/teacher."
if free / 2**30 < 40:
    print("Warning: under 40 GB of GPU memory free. Shut down other notebooks' kernels (Running tab) first.")
'''),
    md(r'''
## Settings and data
`TEACHER_CANDIDATES` is tried in order in the next section. `K_SAMPLES` written forecasts are averaged (in log-odds) per question. Thinking is on: the model reasons privately first, then writes the visible rationale that the student will learn from.
'''),
    code(r'''
TEACHER_CANDIDATES = [
    "Qwen/Qwen3.5-27B-FP8",         # dense 27B, 8-bit weights (~30 GB): strongest that fits on the A40
    "Qwen/Qwen3.5-27B-GPTQ-Int4",   # same model, 4-bit (~17 GB)
    "Qwen/Qwen3.5-35B-A3B-GPTQ-Int4",  # mixture-of-experts, 3B active: fast but weaker
    "Qwen/Qwen3.5-9B",              # fallback, full precision (~19 GB)
]
TEACHER = None          # set a repo id here to skip the automatic choice below
PROMPT_VERSION = "v2"   # "v1": first prompt; "v2": adds the note that the background can be staler than the crowd
K_SAMPLES = 2           # answers per question, averaged; 2 keeps validation to about an hour
THINKING = True
MAX_NEW_TOKENS = 6144   # thinking plus answer; answers cut off at this length count as failures
TEMPERATURE, TOP_P, TOP_K = 0.6, 0.95, 20
SEED = 42
CHUNK = 50              # questions per save, so an interrupted run resumes where it stopped
'''
     + SETUP + r'''
common.PROMPT_VERSION = PROMPT_VERSION
RUN_NAME = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + f"_{PROMPT_VERSION}"
OUTPUT_DIR = REPO_DIR / "runs" / "teacher_rationales" / RUN_NAME
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
print("Output:", OUTPUT_DIR)
'''),
    md(r'''
## Choose the teacher and pin a version from before the earliest forecast date
For each candidate this looks up the Hugging Face repository and picks the last revision published **before** the earliest forecast date in the data. A model whose weights were frozen before every forecast date cannot have seen any outcome or any news after the forecast. Candidates with no such revision are skipped.
'''),
    code(r'''
from huggingface_hub import HfApi

api = HfApi()
choice = None
for repo in ([TEACHER] if TEACHER else TEACHER_CANDIDATES):
    try:
        commits = api.list_repo_commits(repo)
        info = api.model_info(repo, files_metadata=True)
    except Exception as exc:
        print(f"{repo:<34} not available ({type(exc).__name__})")
        continue
    size_gb = sum((s.size or 0) for s in info.siblings if s.rfilename.endswith(".safetensors")) / 1e9
    before = [c for c in commits if c.created_at.date().isoformat() < EARLIEST_CUTOFF]
    if not before:
        first = min(c.created_at for c in commits).date()
        print(f"{repo:<34} {size_gb:5.1f} GB, first published {first}: after {EARLIEST_CUTOFF}, skipped")
        continue
    pinned = max(before, key=lambda c: c.created_at)
    print(f"{repo:<34} {size_gb:5.1f} GB, pinned revision {pinned.commit_id[:10]} from {pinned.created_at.date()}")
    if choice is None:
        choice = (repo, pinned.commit_id, pinned.created_at.date().isoformat(), size_gb)
assert choice, "No candidate is available with a revision before the earliest forecast date."
TEACHER, TEACHER_REVISION, TEACHER_DATE, _ = choice
print(f"\nTeacher: {TEACHER} @ {TEACHER_REVISION[:10]} ({TEACHER_DATE})")
'''),
    md(r'''
## Load the teacher
The model is cached on `/opt` after the first download (about 30 GB for the FP8 27B). Loading then takes about 3 minutes. If this cell fails, copy the last 30 lines of the error into the thread, then set `TEACHER` above to the next candidate and rerun from the settings cell (restart the kernel first).
'''),
    code(r'''
from vllm import LLM, SamplingParams

# The server container has only 8 GB of RAM, and vLLM's torch.compile step is killed for using more. Skip it
# (mode 0) but keep CUDA graphs for decoding: about 440 tokens/s on the A40, versus about 30 in eager mode.
# Prefix caching is off because vLLM marks it experimental for Qwen3.5's linear-attention layers.
llm_args = dict(model=TEACHER, revision=TEACHER_REVISION, max_model_len=MAX_NEW_TOKENS + 4096,
                gpu_memory_utilization=0.92, enable_prefix_caching=False, seed=SEED,
                compilation_config={"mode": 0, "cudagraph_mode": "FULL_DECODE_ONLY",
                                    "cudagraph_capture_sizes": [1, 2, 4, 8, 16, 24, 32, 48, 64]})
try:  # the Qwen3.5 checkpoints include a vision tower; no images are used, so skip its memory
    llm = LLM(**llm_args, limit_mm_per_prompt={"image": 0, "video": 0})
except (TypeError, ValueError) as exc:
    print("Loading without the image limit:", exc)
    llm = LLM(**llm_args)
sampling = SamplingParams(n=K_SAMPLES, temperature=TEMPERATURE, top_p=TOP_P, top_k=TOP_K, max_tokens=MAX_NEW_TOKENS)
tokenizer = llm.get_tokenizer()
example = tokenizer.apply_chat_template(common.messages(splits["validation"][0]), tokenize=False,
                                        add_generation_prompt=True, enable_thinking=THINKING)
print(f"Prompt length for the first validation question: {len(tokenizer(example).input_ids)} tokens")
print(example[-1500:])
'''),
    code(r'''
def run_teacher(split):
    """Generates K_SAMPLES answers per question in `split`, saving after each chunk and resuming if rerun."""
    path = OUTPUT_DIR / f"{split}_teacher.jsonl"
    done = {}
    if path.exists():
        done = {r["event_key"]: r for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())}
    todo = [r for r in splits[split] if r["event_key"] not in done]
    print(f"{split}: {len(done)} done, {len(todo)} to go")
    started, new_tokens = time.time(), 0
    for start in range(0, len(todo), CHUNK):
        chunk = todo[start:start + CHUNK]
        outputs = llm.chat([common.messages(r) for r in chunk], sampling, use_tqdm=True,
                           chat_template_kwargs={"enable_thinking": THINKING})
        with path.open("a", encoding="utf-8") as handle:
            for row, out in zip(chunk, outputs):
                samples = []
                for o in out.outputs:
                    parsed = common.parse_answer(o.text)
                    if o.finish_reason == "length" and parsed["error"] is not None:
                        parsed["error"] = "cut_off"  # hit MAX_NEW_TOKENS before writing a usable answer
                    new_tokens += len(o.token_ids)
                    samples.append({"probability": parsed["probability"], "rationale": parsed["rationale"],
                                    "error": parsed["error"], "tokens": len(o.token_ids),
                                    "thinking": parsed["thinking"]})
                record = {"event_key": row["event_key"], "family": row["family"],
                          "crowd_probability": row["crowd_probability"], "samples": samples}
                done[row["event_key"]] = record
                handle.write(json.dumps(record, ensure_ascii=False) + "\n")
        elapsed = time.time() - started
        finished = start + len(chunk)
        left_min = (len(todo) - finished) * elapsed / finished / 60
        print(f"  {len(done)}/{len(splits[split])} questions | {new_tokens / elapsed:.0f} generated tokens/s | "
              f"about {left_min:.0f} min left")
    return [done[r["event_key"]] for r in splits[split]]


def teacher_forecasts(records):
    forecasts, valid = [], []
    for rec in records:
        p, n = common.aggregate([s["probability"] for s in rec["samples"]], rec["crowd_probability"])
        forecasts.append(p)
        valid.append(n)
    return np.array(forecasts), np.array(valid)


def describe(records):
    errors = {}
    for rec in records:
        for s in rec["samples"]:
            errors[s["error"] or "ok"] = errors.get(s["error"] or "ok", 0) + 1
    tokens = [s["tokens"] for rec in records for s in rec["samples"]]
    print("Answers:", errors, f"| tokens per answer: median {int(np.median(tokens))}, 90th pct {int(np.percentile(tokens, 90))}")


train_crowd = np.array([r["crowd_probability"] for r in splits["train"]])
train_y = np.array([r["label"] for r in splits["train"]])


def score(split, records):
    rows = splits[split]
    crowd = np.array([r["crowd_probability"] for r in rows])
    teacher, valid = teacher_forecasts(records)
    forecasts = {"raw_crowd": crowd, "platt_crowd": common.platt(train_crowd, train_y, crowd),
                 "teacher": teacher, "teacher_halfway": common.halfway(teacher, crowd),
                 "halfway_10_90": common.halfway_in_band(teacher, crowd)}
    describe(records)
    print(f"Questions with no usable answer (crowd used instead): {int((valid == 0).sum())}\n")
    return forecasts, common.report(forecasts, rows, domains[split])
'''),
    md(r'''
## Part A: validation (the go/no-go check)
Lower Brier is better. Rows:
* **raw_crowd**, and **platt_crowd** (the crowd recalibrated on train; best so far on test).
* **teacher**: the average of the teacher's probabilities (log-odds).
* **teacher_halfway**: halfway between the crowd and the teacher in log-odds (no fitted weights).

Columns: the four Brier slices; **vs crowd** is the Brier difference from the raw crowd (negative is better) with a 95% interval from resampling whole families, and **beats** is the share of resamples where it beats the crowd; **moved** counts questions moved at least 2 points from the crowd, **dir acc** is how often those moves went the right way, and **crowd-impl** is how often they would if the crowd were exactly right. Validation is small and two families (Brazil's election, 39 questions; US-Iran, 28) dominate it, so read the family-weighted column and the interval, not just the overall number.
'''),
    code(r'''
val_records = run_teacher("validation")
val_forecasts, val_report = score("validation", val_records)
best = min(("teacher", "teacher_halfway"), key=lambda k: val_report[k]["brier"]["overall"])
crowd_val = val_report["raw_crowd"]["brier"]
GO = (val_report[best]["brier"]["overall"] < crowd_val["overall"]
      and val_report[best]["brier"]["family_weighted"] < crowd_val["family_weighted"])
print(f"\nGo/no-go: {best} {'beats' if GO else 'does not beat'} the raw crowd on both overall and family-weighted validation Brier.")
(OUTPUT_DIR / "validation_summary.json").write_text(json.dumps({
    "teacher": TEACHER, "revision": TEACHER_REVISION, "revision_date": TEACHER_DATE, "earliest_cutoff": EARLIEST_CUTOFF,
    "prompt_version": common.PROMPT_VERSION, "k_samples": K_SAMPLES, "thinking": THINKING, "max_new_tokens": MAX_NEW_TOKENS,
    "temperature": TEMPERATURE, "top_p": TOP_P, "top_k": TOP_K, "seed": SEED,
    "data_sha256": data_sha256, "report": val_report, "go": GO}, indent=2), encoding="utf-8")
'''),
    md(r'''
### Read a few rationales
Three validation questions where the teacher moved furthest from the crowd, with one of its rationales each. Outcomes are shown last so you can judge the reasoning first.
'''),
    code(r'''
moves = np.abs(val_forecasts["teacher"] - val_forecasts["raw_crowd"])
for i in np.argsort(-moves)[:3]:
    row, rec = splits["validation"][i], val_records[i]
    sample = next((s for s in rec["samples"] if s["error"] is None), None)
    print(f"Q: {row['input']['question']}")
    sample_text = ", ".join("-" if s["probability"] is None else f"{s['probability']:.2f}" for s in rec["samples"])
    print(f"crowd {row['crowd_probability']:.3f} -> teacher {val_forecasts['teacher'][i]:.3f} (samples: {sample_text})")
    print("Rationale:", sample["rationale"] if sample else "(none parsed)")
    print("Outcome:", "Yes" if row["label"] else "No", "\n")
'''),
    md(r'''
### Where does the teacher help?
Brier by family group and by how extreme the crowd was, then the five questions where the teacher's forecast cost the most against the crowd.
'''),
    code(r'''
vf, rows = val_forecasts, splits["validation"]
y = np.array([r["label"] for r in rows]); fam = np.array([r["family"] for r in rows]); crowd = vf["raw_crowd"]
dom = np.array([domains["validation"][f] for f in fam]); big = ["brazil-elections-2026", "us-iran-israel-2026"]
groups = {"Brazil": fam == big[0], "US-Iran": fam == big[1], "other political": (dom == "political") & ~np.isin(fam, big),
          "nonpolitical": dom == "nonpolitical", "crowd 10-90%": (crowd >= .1) & (crowd <= .9),
          "crowd <10% or >90%": (crowd < .1) | (crowd > .9)}
for name, m in groups.items():
    print(f"{name:<20}{int(m.sum()):>4}  " + "  ".join(f"{k} {common.brier(vf[k][m], y[m]):.4f}"
                                                   for k in ("raw_crowd", "teacher", "teacher_halfway", "halfway_10_90")))
loss = (vf["teacher"] - y) ** 2 - (crowd - y) ** 2
for i in np.argsort(-loss)[:5]:
    print(f"\n{rows[i]['input']['question'][:120]}\n  crowd {crowd[i]:.3f} -> teacher {vf['teacher'][i]:.3f}, outcome {y[i]}")
'''),
    md(r'''
## Part B: training rationales (only if Part A looks promising)
Set `RUN_TRAIN = True` to override the go/no-go result. This writes `K_SAMPLES` rationales per training question and takes several hours; the estimate printed after the first chunk is more accurate. If it stops, rerun this cell: finished questions are kept.
'''),
    code(r'''
RUN_TRAIN = GO
if RUN_TRAIN:
    train_records = run_teacher("train")
    # The teacher is zero-shot, so the training questions are a second, larger evaluation set for it
    # (Platt is fitted on these same outcomes, so its row is in-sample here).
    train_forecasts, train_report = score("train", train_records)
    (OUTPUT_DIR / "train_summary.json").write_text(json.dumps({"teacher": TEACHER, "revision": TEACHER_REVISION,
                                                                "report": train_report}, indent=2), encoding="utf-8")
else:
    print("Skipped: the teacher did not beat the crowd on validation. Set RUN_TRAIN = True to generate anyway.")
'''),
    md(r'''
## Part C: test forecasts (final evaluation only)
Leave `RUN_TEST = False` until the student has been chosen on validation. The test set should be scored once.
'''),
    code(r'''
RUN_TEST = False
if RUN_TEST:
    test_records = run_teacher("test")
    test_forecasts, test_report = score("test", test_records)
    (OUTPUT_DIR / "test_summary.json").write_text(json.dumps({"teacher": TEACHER, "revision": TEACHER_REVISION,
                                                               "report": test_report}, indent=2), encoding="utf-8")
'''),
    md(r'''
## Export the rationales for the repository
Copies the answers (probabilities, rationales and error codes; no private thinking, no outcomes) and the summaries to `experiments/teacher_rationales/runs/<run>/`, small enough to commit. The full output with thinking stays in `runs/teacher_rationales/<run>/` on the server.
'''),
    code(r'''
EXPORT_DIR = REPO_DIR / "experiments" / "teacher_rationales" / "runs" / RUN_NAME
EXPORT_DIR.mkdir(parents=True, exist_ok=True)
for path in sorted(OUTPUT_DIR.glob("*_teacher.jsonl")):
    with path.open(encoding="utf-8") as src, (EXPORT_DIR / path.name).open("w", encoding="utf-8") as dst:
        for line in src:
            rec = json.loads(line)
            for s in rec["samples"]:
                s.pop("thinking", None)
            dst.write(json.dumps(rec, ensure_ascii=False) + "\n")
for path in OUTPUT_DIR.glob("*_summary.json"):
    shutil.copy(path, EXPORT_DIR / path.name)
print("Exported to", EXPORT_DIR.relative_to(REPO_DIR))
for path in sorted(EXPORT_DIR.iterdir()):
    print(f"  {path.name}  {path.stat().st_size / 1e6:.1f} MB")
'''),
]


STUDENT_CELLS = [
    md(r"""
# Train a small student on the teacher's rationales (JupyterLab)

Step 2 of the teacher-rationale experiment (plan: `experiments/teacher_rationales/README.md`). It needs the training rationales from step 1 (`notebooks/teacher_rationales_jupyterlab.ipynb`, Part B).

A small Qwen3.5 chat model gets a LoRA adapter and learns to write the teacher's visible answer (a short rationale, then a probability) from the same prompt the teacher saw. It does not think first, so it is quick to run. Three versions are trained, each from scratch:

* **all**: every usable teacher answer (up to 4 per training question).
* **filtered**: only the answers whose probability scored at least as well as the crowd on that training question. This is the only place outcomes enter, and only for training questions.
* **prob_only** (control): the teacher's probability without the rationale. If this does as well as the rationale arms, the written reasoning is not what helps.

After each epoch the student writes 4 answers per validation question; their average (in log-odds) is its forecast. Validation picks the version and epoch. The test set is scored once at the end, in the last section, together with the teacher's test forecasts.

**Before running:** use the kernel **Python 3.11 (Qwen3.5)** (made by `scripts/setup_qwen35_env.sh`), and shut down the teacher notebook's kernel so the GPU is free.
"""),
    code(r"""
import sys, importlib.util
import torch, transformers, peft
print("Python", sys.version.split()[0], "| torch", torch.__version__, "| transformers", transformers.__version__, "| peft", peft.__version__)
assert sys.version_info >= (3, 11), "Wrong kernel: choose 'Python 3.11 (Qwen3.5)' under Kernel > Change Kernel."
assert torch.cuda.is_available(), "No GPU visible."
free, total = torch.cuda.mem_get_info()
print(f"GPU: {torch.cuda.get_device_name()} | {free / 2**30:.1f} of {total / 2**30:.1f} GB free")
print("Fast linear-attention kernel:", "yes" if importlib.util.find_spec("fla") else "no (built-in path, slower)")
"""),
    md(r"""
## Settings and data
`TEACHER_RUN` defaults to the newest teacher run on this server that has training rationales. `ARMS` lists the versions to train; drop `prob_only` to save about a third of the time.
"""),
    code(r"""
STUDENT = "Qwen/Qwen3.5-2B"   # the post-trained chat model, not -Base: it has to write text
TEACHER_RUN = None            # e.g. "20261201T093000Z"; None picks the newest run with train_teacher.jsonl
ARMS = ["all", "filtered", "prob_only"]
EPOCHS = 3
BATCH_SIZE = 4
GRAD_ACCUM = 4                # 16 examples per optimizer step
LEARNING_RATE = 1e-4
LORA_R, LORA_ALPHA = 16, 32
MAX_LEN = 2560                # prompt plus answer, in tokens; longer examples are skipped and counted
EVAL_SAMPLES = 4
GEN_TOKENS = 320
TEMPERATURE, TOP_P, TOP_K = 0.6, 0.95, 20
GEN_BATCH = 16
SEED = 42
""" + SETUP + r"""
import math
import random
import torch

random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)
DEVICE, DTYPE = "cuda", torch.bfloat16

runs_root = REPO_DIR / "runs" / "teacher_rationales"
exported_root = REPO_DIR / "experiments" / "teacher_rationales" / "runs"
candidates = [d for root in (runs_root, exported_root) if root.is_dir() for d in root.iterdir()
              if (d / "train_teacher.jsonl").exists() and (TEACHER_RUN is None or d.name == TEACHER_RUN)]
assert candidates, "No teacher run with train_teacher.jsonl found. Run Part B of the teacher notebook first."
TEACHER_DIR = max(candidates, key=lambda d: d.name)
print("Teacher run:", TEACHER_DIR.relative_to(REPO_DIR))


def read_records(split):
    path = TEACHER_DIR / f"{split}_teacher.jsonl"
    if not path.exists():
        return None
    by_key = {r["event_key"]: r for r in map(json.loads, path.read_text(encoding="utf-8").splitlines())}
    missing = [r["event_key"] for r in splits[split] if r["event_key"] not in by_key]
    assert not missing, f"{split}: {len(missing)} questions have no teacher answers yet"
    return [by_key[r["event_key"]] for r in splits[split]]


teacher_records = {split: read_records(split) for split in common.SPLITS}
RUN_NAME = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
OUTPUT_DIR = REPO_DIR / "runs" / "student_rationales" / RUN_NAME
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
print("Output:", OUTPUT_DIR)
"""),
    md(r"""
## Build the training sets
Each usable teacher answer becomes one example. The table shows how many examples and questions each version keeps.
"""),
    code(r"""
def build_examples(arm):
    examples = []
    for row, rec in zip(splits["train"], teacher_records["train"]):
        y, crowd = row["label"], row["crowd_probability"]
        for s in rec["samples"]:
            if s["error"] is not None:
                continue
            if arm == "filtered" and (s["probability"] - y) ** 2 > (crowd - y) ** 2 + 1e-12:
                continue
            rationale = "" if arm == "prob_only" else s["rationale"]
            examples.append({"row": row, "target": common.target_text(rationale, s["probability"])})
    return examples


train_sets = {arm: build_examples(arm) for arm in ARMS}
for arm, examples in train_sets.items():
    print(f"{arm:<10} {len(examples):>5} examples from {len({e['row']['event_key'] for e in examples}):>3} questions")
print("\nExample target:\n" + train_sets[ARMS[0]][0]["target"])
"""),
    md(r"""
## Model, prompt and helpers
The student's weights are pinned to the last revision published before the earliest forecast date, like the teacher's. Only the text model gets adapters. The prompt is the teacher's prompt with thinking switched off; the loss covers only the answer tokens.
"""),
    code(r"""
import transformers
from peft import LoraConfig, get_peft_model
from transformers import AutoTokenizer
from transformers.utils import logging as hf_logging

pinned = common.pinned_revision(STUDENT, EARLIEST_CUTOFF)
assert pinned, f"{STUDENT} has no revision published before {EARLIEST_CUTOFF}"
STUDENT_REVISION, STUDENT_DATE = pinned
print(f"Student: {STUDENT} @ {STUDENT_REVISION[:10]} ({STUDENT_DATE})")
tokenizer = AutoTokenizer.from_pretrained(STUDENT, revision=STUDENT_REVISION)
END = "<|im_end|>" if "<|im_end|>" in tokenizer.get_vocab() else tokenizer.eos_token
END_ID = tokenizer.convert_tokens_to_ids(END)
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token


def prompt_text(row):
    text = tokenizer.apply_chat_template(common.messages(row), tokenize=False, add_generation_prompt=True,
                                         enable_thinking=False)
    if text.rstrip().endswith("<think>"):  # a template that ignores enable_thinking: close the empty block
        text = text.rstrip() + "\n\n</think>\n\n"
    return text


def load_student():
    hf_logging.set_verbosity_error()
    try:
        for name in ("Qwen3_5ForCausalLM", "AutoModelForImageTextToText", "AutoModelForCausalLM"):
            cls = getattr(transformers, name, None)
            if cls is None:
                continue
            try:
                model, info = cls.from_pretrained(STUDENT, revision=STUDENT_REVISION, dtype=DTYPE,
                                                  device_map={"": DEVICE}, output_loading_info=True)
            except Exception as exc:
                print(f"{name}: could not load ({type(exc).__name__}: {str(exc)[:200]})")
                continue
            missing = [k for k in info["missing_keys"] if "visual" not in k]
            if missing:
                print(f"{name}: weights missing ({missing[:3]}), trying the next loader")
                del model
                torch.cuda.empty_cache()
                continue
            print("Loaded with", name)
            return model
    finally:
        hf_logging.set_verbosity_warning()
    raise RuntimeError("No loader could read the student checkpoint.")


def encode(row, target):
    prompt_ids = tokenizer(prompt_text(row), add_special_tokens=False).input_ids
    answer_ids = tokenizer(target, add_special_tokens=False).input_ids + [END_ID]
    ids = prompt_ids + answer_ids
    if len(ids) > MAX_LEN:
        return None
    return {"input_ids": ids, "labels": [-100] * len(prompt_ids) + answer_ids}


def collate(items):
    width = max(len(x["input_ids"]) for x in items)
    pad = tokenizer.pad_token_id
    ids = torch.tensor([x["input_ids"] + [pad] * (width - len(x["input_ids"])) for x in items])
    labels = torch.tensor([x["labels"] + [-100] * (width - len(x["labels"])) for x in items])
    mask = torch.tensor([[1] * len(x["input_ids"]) + [0] * (width - len(x["input_ids"])) for x in items])
    return ids.to(DEVICE), mask.to(DEVICE), labels.to(DEVICE)


@torch.no_grad()
def generate(model, rows, k=EVAL_SAMPLES):
    # Returns, per row, k parsed answers. Prompts are batched by length to keep left padding short.
    model.eval()
    tokenizer.padding_side = "left"
    prompts = [prompt_text(r) for r in rows]
    order = sorted(range(len(rows)), key=lambda i: len(prompts[i]))
    results = [None] * len(rows)
    for start in range(0, len(order), GEN_BATCH):
        idx = order[start:start + GEN_BATCH]
        enc = tokenizer([prompts[i] for i in idx], return_tensors="pt", padding=True, add_special_tokens=False).to(DEVICE)
        out = model.generate(**enc, do_sample=True, temperature=TEMPERATURE, top_p=TOP_P, top_k=TOP_K,
                             num_return_sequences=k, max_new_tokens=GEN_TOKENS, pad_token_id=tokenizer.pad_token_id)
        texts = tokenizer.batch_decode(out[:, enc.input_ids.shape[1]:], skip_special_tokens=True)
        for j, i in enumerate(idx):
            results[i] = [common.parse_answer(t) | {"text": t} for t in texts[j * k:(j + 1) * k]]
    tokenizer.padding_side = "right"
    return results


def forecasts_from(answers, rows):
    out, valid = [], []
    for row, samples in zip(rows, answers):
        p, n = common.aggregate([s["probability"] for s in samples], row["crowd_probability"])
        out.append(p)
        valid.append(n)
    return np.array(out), np.array(valid)


def teacher_forecast(split):
    recs = teacher_records[split]
    if recs is None:
        return None
    return np.array([common.aggregate([s["probability"] for s in r["samples"]], r["crowd_probability"])[0] for r in recs])


train_crowd = np.array([r["crowd_probability"] for r in splits["train"]])
train_y = np.array([r["label"] for r in splits["train"]])


def baselines(split):
    rows = splits[split]
    crowd = np.array([r["crowd_probability"] for r in rows])
    out = {"raw_crowd": crowd, "platt_crowd": common.platt(train_crowd, train_y, crowd)}
    teacher = teacher_forecast(split)
    if teacher is not None:
        out["teacher"] = teacher
        out["teacher_halfway"] = common.halfway(teacher, crowd)
    return out


val_rows = splits["validation"]
val_y = np.array([r["label"] for r in val_rows])
val_fam = np.array([r["family"] for r in val_rows])
val_crowd = np.array([r["crowd_probability"] for r in val_rows])
print("Validation baselines:")
_ = common.report(baselines("validation"), val_rows, domains["validation"])
"""),
    md(r"""
## Train each version and score every epoch on validation
Roughly 10 to 25 minutes per version, depending on how many examples it keeps. Each epoch prints the student's validation Brier (overall and family-weighted) and how many of its answers could be parsed. The adapter of every epoch is saved, so the choice can be made afterwards.
"""),
    code(r"""
history = []
for arm in ARMS:
    encoded = [e for e in (encode(x["row"], x["target"]) for x in train_sets[arm]) if e is not None]
    skipped = len(train_sets[arm]) - len(encoded)
    print(f"\n=== {arm}: {len(encoded)} examples ({skipped} longer than {MAX_LEN} tokens skipped)")
    torch.manual_seed(SEED); random.seed(SEED)
    model = get_peft_model(load_student(), LoraConfig(
        r=LORA_R, lora_alpha=LORA_ALPHA, lora_dropout=0.05, task_type="CAUSAL_LM",
        target_modules=r".*\.layers\.\d+\..*(q_proj|v_proj|in_proj_qkv)"))
    model.print_trainable_parameters()
    if hasattr(model, "gradient_checkpointing_enable"):
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.enable_input_require_grads()
    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(params, lr=LEARNING_RATE, weight_decay=0.0)
    steps_per_epoch = math.ceil(len(encoded) / (BATCH_SIZE * GRAD_ACCUM))
    total_steps = steps_per_epoch * EPOCHS
    warmup = max(1, total_steps // 20)
    scheduler = torch.optim.lr_scheduler.LambdaLR(
        optimizer, lambda s: min((s + 1) / warmup, max(0.0, (total_steps - s) / max(1, total_steps - warmup))))
    for epoch in range(1, EPOCHS + 1):
        model.train()
        random.shuffle(encoded)
        started, losses = time.time(), []
        for start in range(0, len(encoded), BATCH_SIZE):
            ids, mask, labels = collate(encoded[start:start + BATCH_SIZE])
            loss = model(input_ids=ids, attention_mask=mask, labels=labels, use_cache=False).loss
            (loss / GRAD_ACCUM).backward()
            losses.append(loss.item())
            if (start // BATCH_SIZE + 1) % GRAD_ACCUM == 0 or start + BATCH_SIZE >= len(encoded):
                torch.nn.utils.clip_grad_norm_(params, 1.0)
                optimizer.step(); scheduler.step(); optimizer.zero_grad(set_to_none=True)
        adapter_dir = OUTPUT_DIR / f"{arm}_epoch{epoch}"
        model.save_pretrained(adapter_dir)
        answers = generate(model, val_rows)
        forecast, valid = forecasts_from(answers, val_rows)
        entry = {"arm": arm, "epoch": epoch, "train_loss": float(np.mean(losses)),
                 "validation_brier": common.brier(forecast, val_y),
                 "validation_family_weighted": common.family_weighted(forecast, val_y, val_fam),
                 "usable_answers": int(sum(s["probability"] is not None for a in answers for s in a)),
                 "no_answer_questions": int((valid == 0).sum()),
                 "mean_abs_move": float(np.abs(forecast - val_crowd).mean())}
        history.append(entry)
        with (adapter_dir / "validation_answers.jsonl").open("w", encoding="utf-8") as handle:
            for row, a, p in zip(val_rows, answers, forecast):
                handle.write(json.dumps({"event_key": row["event_key"], "forecast": float(p),
                                         "samples": [{k: s[k] for k in ("probability", "rationale", "error", "text")} for s in a]},
                                        ensure_ascii=False) + "\n")
        print(f"epoch {epoch}: loss {entry['train_loss']:.3f} | validation Brier {entry['validation_brier']:.5f} "
              f"(crowd {common.brier(val_crowd, val_y):.5f}) | family-weighted {entry['validation_family_weighted']:.5f} "
              f"(crowd {common.family_weighted(val_crowd, val_y, val_fam):.5f}) | usable answers "
              f"{entry['usable_answers']}/{len(val_rows) * EVAL_SAMPLES} | mean move {entry['mean_abs_move']:.3f} | "
              f"{(time.time() - started) / 60:.1f} min")
    del model, optimizer, params
    torch.cuda.empty_cache()
(OUTPUT_DIR / "history.json").write_text(json.dumps(history, indent=2), encoding="utf-8")
"""),
    md(r"""
## Choose on validation
The chosen student is the version and epoch with the lowest overall validation Brier, **provided** it also beats the raw crowd on family-weighted Brier; otherwise the selected forecast is the crowd. The full report for the best epoch of each version follows, next to the crowd, Platt and the teacher.
"""),
    code(r"""
from peft import PeftModel

crowd_overall = common.brier(val_crowd, val_y)
crowd_fw = common.family_weighted(val_crowd, val_y, val_fam)
best_by_arm = {arm: min((h for h in history if h["arm"] == arm), key=lambda h: h["validation_brier"]) for arm in ARMS}
chosen = min(best_by_arm.values(), key=lambda h: h["validation_brier"])
beats = chosen["validation_brier"] < crowd_overall and chosen["validation_family_weighted"] < crowd_fw
CHOSEN = (chosen["arm"], chosen["epoch"]) if beats else None
print("Chosen:", f"{chosen['arm']} epoch {chosen['epoch']}" if CHOSEN else
      f"none (best was {chosen['arm']} epoch {chosen['epoch']}, which does not beat the crowd); the crowd is the selected forecast")

val_forecasts = baselines("validation")
for arm, h in best_by_arm.items():
    rows = [json.loads(l) for l in (OUTPUT_DIR / f"{arm}_epoch{h['epoch']}" / "validation_answers.jsonl").read_text(encoding="utf-8").splitlines()]
    val_forecasts[f"student_{arm}_e{h['epoch']}"] = np.array([r["forecast"] for r in rows])
val_report = common.report(val_forecasts, val_rows, domains["validation"])
(OUTPUT_DIR / "validation_summary.json").write_text(json.dumps({
    "student": STUDENT, "revision": STUDENT_REVISION, "teacher_run": TEACHER_DIR.name, "arms": ARMS, "epochs": EPOCHS,
    "lr": LEARNING_RATE, "lora_r": LORA_R, "eval_samples": EVAL_SAMPLES, "history": history,
    "chosen": CHOSEN, "report": val_report}, indent=2), encoding="utf-8")
"""),
    md(r"""
## Final: score the test set once
Run this only after the choice above is final and the teacher notebook's Part C has produced `test_teacher.jsonl` (rerun the settings cell afterwards so it is picked up). It scores the crowd, Platt, the teacher, the chosen student (or the crowd if none was chosen) and, for analysis only, the best epoch of each version.
"""),
    code(r"""
RUN_TEST = False
if RUN_TEST:
    teacher_records["test"] = read_records("test")
    test_rows = splits["test"]
    test_forecasts = baselines("test")
    test_crowd = test_forecasts["raw_crowd"]
    per_arm = {}
    for arm, h in best_by_arm.items():
        model = PeftModel.from_pretrained(load_student(), OUTPUT_DIR / f"{arm}_epoch{h['epoch']}")
        answers = generate(model, test_rows)
        per_arm[arm], _ = forecasts_from(answers, test_rows)
        with (OUTPUT_DIR / f"test_answers_{arm}.jsonl").open("w", encoding="utf-8") as handle:
            for row, a, p in zip(test_rows, answers, per_arm[arm]):
                handle.write(json.dumps({"event_key": row["event_key"], "forecast": float(p),
                                         "samples": [{k: s[k] for k in ("probability", "rationale", "error")} for s in a]},
                                        ensure_ascii=False) + "\n")
        del model
        torch.cuda.empty_cache()
    test_forecasts["selected_student"] = per_arm[CHOSEN[0]] if CHOSEN else test_crowd
    for arm, h in best_by_arm.items():
        test_forecasts[f"student_{arm}_e{h['epoch']}"] = per_arm[arm]
    test_report = common.report(test_forecasts, test_rows, domains["test"])
    (OUTPUT_DIR / "test_summary.json").write_text(json.dumps({"chosen": CHOSEN, "report": test_report}, indent=2), encoding="utf-8")
"""),
    md(r"""
## Export the summaries for the repository
Copies the summaries and the validation and test answers (no adapters) to `experiments/teacher_rationales/student_runs/<run>/`, small enough to commit.
"""),
    code(r"""
EXPORT_DIR = REPO_DIR / "experiments" / "teacher_rationales" / "student_runs" / RUN_NAME
EXPORT_DIR.mkdir(parents=True, exist_ok=True)
for path in list(OUTPUT_DIR.glob("*.json")) + list(OUTPUT_DIR.glob("test_answers_*.jsonl")):
    shutil.copy(path, EXPORT_DIR / path.name)
for arm, h in best_by_arm.items():
    shutil.copy(OUTPUT_DIR / f"{arm}_epoch{h['epoch']}" / "validation_answers.jsonl", EXPORT_DIR / f"validation_answers_{arm}.jsonl")
print("Exported to", EXPORT_DIR.relative_to(REPO_DIR))
for path in sorted(EXPORT_DIR.iterdir()):
    print(f"  {path.name}  {path.stat().st_size / 1e6:.2f} MB")
"""),
]


if __name__ == "__main__":
    write(ROOT / "notebooks" / "teacher_rationales_jupyterlab.ipynb", TEACHER_CELLS, "teacher-vllm",
          "Python 3.12 (teacher vLLM)")
    write(ROOT / "notebooks" / "train_student_on_rationales_jupyterlab.ipynb", STUDENT_CELLS, "qwen35",
          "Python 3.11 (Qwen3.5)")
