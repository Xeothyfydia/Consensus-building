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

* **Part A (validation, ~15 to 30 min):** the teacher forecasts the 100 validation questions 4 times each. This is the go/no-go check: if a 27B reasoning model cannot beat the crowd on validation, a small student trained on its rationales is unlikely to.
* **Part B (train, ~1 to 2 h):** only if Part A looks promising, the teacher writes 4 rationales for each of the 500 training questions. These are the student's training targets (step 2, `notebooks/train_student_on_rationales_jupyterlab.ipynb`).
* **Part C (test):** leave off until the final evaluation. It generates the teacher's test forecasts once, for the final comparison.

Outcomes are never put in a prompt. They are used only to score forecasts.

**Before running:** build the environment once from a terminal with `DATA_ROOT=/opt/teacher bash scripts/setup_teacher_env.sh`, then choose the kernel **Python 3.12 (teacher vLLM)** (Kernel > Change Kernel).
'''),
    code(r'''
# Checks the kernel, the GPU and the disk that will hold the model download.
import sys, os, shutil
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
K_SAMPLES = 4
THINKING = True
MAX_NEW_TOKENS = 8192   # thinking plus answer; answers cut off at this length count as failures
TEMPERATURE, TOP_P, TOP_K = 0.6, 0.95, 20
SEED = 42
CHUNK = 50              # questions per save, so an interrupted run resumes where it stopped
'''
     + SETUP + r'''
RUN_NAME = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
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
The first run downloads the model into the cache on `/opt` (about 30 GB for the FP8 27B; a few minutes). Loading then takes a few more minutes while vLLM compiles. If this cell fails, copy the last 30 lines of the error into the thread, then set `TEACHER` above to the next candidate and rerun from the settings cell (restart the kernel first).
'''),
    code(r'''
from vllm import LLM, SamplingParams

llm_args = dict(model=TEACHER, revision=TEACHER_REVISION, max_model_len=MAX_NEW_TOKENS + 4096,
                gpu_memory_utilization=0.92, enable_prefix_caching=True, seed=SEED)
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
                 "teacher": teacher, "teacher_halfway": common.halfway(teacher, crowd)}
    describe(records)
    print(f"Questions with no usable answer (crowd used instead): {int((valid == 0).sum())}\n")
    return forecasts, common.report(forecasts, rows, domains[split])
'''),
    md(r'''
## Part A: validation (the go/no-go check)
Lower Brier is better. Rows:
* **raw_crowd**, and **platt_crowd** (the crowd recalibrated on train; best so far on test).
* **teacher**: the average of the teacher's 4 probabilities.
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
    "k_samples": K_SAMPLES, "thinking": THINKING, "max_new_tokens": MAX_NEW_TOKENS,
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
## Part B: training rationales (only if Part A looks promising)
Set `RUN_TRAIN = True` to override the go/no-go result. This writes 4 rationales per training question and takes roughly 1 to 2 hours; the estimate printed after the first chunk is more accurate. If it stops, rerun this cell: finished questions are kept.
'''),
    code(r'''
RUN_TRAIN = GO
if RUN_TRAIN:
    train_records = run_teacher("train")
    teacher_train, _ = teacher_forecasts(train_records)
    describe(train_records)
    print(f"Train Brier (for information; the teacher never saw these outcomes): crowd {common.brier(train_crowd, train_y):.5f}, "
          f"teacher {common.brier(teacher_train, train_y):.5f}, halfway {common.brier(common.halfway(teacher_train, train_crowd), train_y):.5f}")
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


if __name__ == "__main__":
    write(ROOT / "notebooks" / "teacher_rationales_jupyterlab.ipynb", TEACHER_CELLS, "teacher-vllm",
          "Python 3.12 (teacher vLLM)")
