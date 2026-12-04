"""Writes notebooks/small_model_hard_numbers_jupyterlab.ipynb. Edit the cells here, not in the notebook.

python experiments/small_model_hard_numbers/make_notebook.py   (from the repository root)
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.strip("\n").splitlines(keepends=True)}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
            "source": text.strip("\n").splitlines(keepends=True)}


CELLS = [
    md(r'''
# Do small models gain from hard numbers too? (JupyterLab, A40)

Blinded Claude forecasters given audited **hard numbers** (latest official prints, rates, guidance, published before each checkpoint) beat the crowd on numeric checkpoint questions, by about 0.01 Brier on fresh events. This notebook asks whether small open models get the same gain.

Each model answers all **550** numeric checkpoint rows from rounds 1 to 3 twice, in two arms that differ only in the hard numbers:
* **with_hn**: question, resolution rules, dated timeline, crowd price, plus the hard numbers and the same guidance the Claude forecasters had;
* **no_hn**: the same without the hard numbers.

Each model runs in its own process (so GPU memory is freed between models), saves after every 64 rows and resumes if rerun. Outcomes are never read here; scoring (`experiments/small_model_hard_numbers/score.py`) runs after you push the outputs.

**Kernel:** Python 3.12 (teacher vLLM). If it is missing, build it once from a terminal with `DATA_ROOT=/opt/teacher bash scripts/setup_teacher_env.sh`.
'''),
    code(r'''
import os, sys, re, json, subprocess, time
from pathlib import Path
os.environ["SETUPTOOLS_USE_DISTUTILS"] = "local"
import torch
REPO_DIR = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
EXP = REPO_DIR / "experiments" / "small_model_hard_numbers"
assert (EXP / "inputs.jsonl").exists(), f"Not found: {EXP / 'inputs.jsonl'}. Is the branch claude/project-thread-2bmjvz checked out?"
assert torch.cuda.is_available(), "No GPU visible. Choose the kernel 'Python 3.12 (teacher vLLM)'."
free, total = torch.cuda.mem_get_info()
print("Python", sys.version.split()[0], "| torch", torch.__version__, "| GPU", torch.cuda.get_device_name(),
      f"| {free / 2**30:.1f} of {total / 2**30:.1f} GB free")
print("Model cache:", os.environ.get("HF_HOME"))
if free / 2**30 < 40:
    print("Warning: under 40 GB of GPU memory free. Shut down other notebooks' kernels (Running tab) first.")
'''),
    md(r'''
## Settings
`MODELS` run in this order. `K` answers per row and arm are averaged (log-odds). Thinking is on, capped at `MAX_NEW_TOKENS`; an answer cut off there counts as a failure and the row falls back to the crowd. The 27B (FP8) is the model from the teacher run; it is optional because it takes many hours here.
'''),
    code(r'''
MODELS = [
    "Qwen/Qwen3.5-2B",
    "Qwen/Qwen3.5-4B",
    "Qwen/Qwen3.5-9B",
    # "Qwen/Qwen3.5-27B-FP8",   # optional, slow (roughly 300 tokens/s on the A40)
]
K = 2
MAX_NEW_TOKENS = 6144
'''),
    code(r'''
def run(model, extra=()):
    """Runs run_model.py for one model in a fresh process; shows progress lines, keeps the full log."""
    out_dir = EXP / "outputs" / model.split("/")[-1]
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-u", str(EXP / "run_model.py"), "--model", model, "--k", str(K),
           "--max-new-tokens", str(MAX_NEW_TOKENS), *extra]
    noise = re.compile(r"^(\(\w+[^)]*\) )?(INFO|DEBUG|WARNING) |it/s\]|s/it\]|^\s*$")
    with open(out_dir / "log.txt", "a", encoding="utf-8") as log:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=EXP)
        for line in proc.stdout:
            log.write(line)
            if not noise.search(line):
                print(line, end="", flush=True)
        code = proc.wait()
    if code != 0:
        tail = (out_dir / "log.txt").read_text(encoding="utf-8").splitlines()[-40:]
        print("\n".join(tail))
        raise RuntimeError(f"{model} stopped with exit code {code}. Copy the lines above into the thread.")
'''),
    md(r'''
## Smoke test (about 5 minutes)
Runs the smallest model on 4 rows and prints one answer per arm, so a broken setup shows up before the long run. These rows are kept and reused by the full run.
'''),
    code(r'''
run(MODELS[0], ["--limit", "4"])
recs = [json.loads(l) for l in (EXP / "outputs" / MODELS[0].split("/")[-1] / "forecasts.jsonl").read_text(encoding="utf-8").splitlines()[:2]]
for r in recs:
    s = r["samples"][0]
    print(f"\n{r['id']} {r['arm']}: crowd {r['crowd']}, answer {s['probability']}, error {s['error']}, {s['tokens']} tokens")
    print("RATIONALE:", s["rationale"][:600])
'''),
    md(r'''
## Full run
Each model prints its tokens per second and the time left after every 64 rows. Expect roughly an hour for the 2B and a few hours for the 9B. If the run stops (or you close the browser and the kernel is restarted), rerun this cell: finished rows are skipped.
'''),
    code(r'''
for model in MODELS:
    t0 = time.time()
    run(model)
    print(f"== {model} finished in {(time.time() - t0) / 60:.0f} min\n")
'''),
    md(r'''
## Quick look (no outcomes): how often each model answered and how far it moved from the crowd
'''),
    code(r'''
import numpy as np
for d in sorted((EXP / "outputs").iterdir()):
    path = d / "forecasts.jsonl"
    if not path.exists():
        continue
    recs = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    for arm in ("with_hn", "no_hn"):
        rr = [r for r in recs if r["arm"] == arm]
        ok = [s for r in rr for s in r["samples"] if s["probability"] is not None]
        n = sum(len(r["samples"]) for r in rr)
        moves = [abs(np.mean([s["probability"] for s in r["samples"] if s["probability"] is not None]) - r["crowd"])
                 for r in rr if any(s["probability"] is not None for s in r["samples"])]
        print(f"{d.name:<18}{arm:<8} rows {len(rr):>3} | answers parsed {len(ok)}/{n} | "
              f"mean move {np.mean(moves) if moves else float('nan'):.3f} | moved 5+ pts {sum(m >= 0.05 for m in moves)}")
'''),
    md(r'''
## Send the outputs back
In a terminal, from `~/Consensus-building`, run these one at a time (the private reasoning in `thinking.jsonl` and the logs stay on the server):

`git add experiments/small_model_hard_numbers/outputs`

`git commit -m "Small-model hard-number test: outputs"`

`git push origin claude/project-thread-2bmjvz`
'''),
]


CELLS_V2 = [
    md(r"""
# Small models and hard numbers, second run (JupyterLab, A40)

The first run was inconclusive: most answers hit the 6,144-token cap while still thinking, so the forecast was read from a draft inside unfinished thinking (README, "First run"). This run fixes that two ways, on the same 550 rows and both arms:
* **nothink**: thinking off; the model writes its rationale and probability directly (a few minutes per model).
* **budget**: thinking on, up to 4,096 tokens; a model still thinking then has its thinking closed and writes its answer. Every answer is a real answer.

Each model runs in its own process, saves every 64 rows and resumes if rerun. **Kernel:** Python 3.12 (teacher vLLM).
"""),
    code(r"""
import os, sys, re, json, subprocess, time
from pathlib import Path
os.environ["SETUPTOOLS_USE_DISTUTILS"] = "local"
import torch
REPO_DIR = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
EXP = REPO_DIR / "experiments" / "small_model_hard_numbers"
assert (EXP / "run_model_v2.py").exists(), "run_model_v2.py not found: run git pull on branch claude/project-thread-2bmjvz first."
assert torch.cuda.is_available(), "No GPU visible. Choose the kernel 'Python 3.12 (teacher vLLM)'."
free, total = torch.cuda.mem_get_info()
print("GPU", torch.cuda.get_device_name(), f"| {free / 2**30:.1f} of {total / 2**30:.1f} GB free")
MODELS = ["Qwen/Qwen3.5-2B", "Qwen/Qwen3.5-4B", "Qwen/Qwen3.5-9B"]
RUNS = [(m, "nothink") for m in MODELS] + [(m, "budget") for m in MODELS]   # fast ones first


def run(model, mode, extra=()):
    out_dir = EXP / "outputs_v2" / f"{model.split('/')[-1]}__{mode}"
    out_dir.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-u", str(EXP / "run_model_v2.py"), "--model", model, "--mode", mode, *extra]
    noise = re.compile(r"^(\(\w+[^)]*\) )?(INFO|DEBUG|WARNING) |it/s\]|s/it\]|^\s*$|UserWarning|return fn\(|deprecated")
    with open(out_dir / "log.txt", "a", encoding="utf-8") as log:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, cwd=EXP)
        for line in proc.stdout:
            log.write(line)
            if not noise.search(line):
                print(line, end="", flush=True)
        code = proc.wait()
    if code != 0:
        print("\n".join((out_dir / "log.txt").read_text(encoding="utf-8").splitlines()[-40:]))
        raise RuntimeError(f"{model} {mode} stopped with exit code {code}. Copy the lines above into the thread.")
"""),
    md(r"""
## Smoke test (about 5 minutes): 4 rows of the 4B with the thinking budget
"""),
    code(r"""
run("Qwen/Qwen3.5-4B", "budget", ["--limit", "4"])
for l in (EXP / "outputs_v2" / "Qwen3.5-4B__budget" / "forecasts.jsonl").read_text(encoding="utf-8").splitlines()[:2]:
    r = json.loads(l)
    for s in r["samples"]:
        print(f"{r['id']} {r['arm']}: crowd {r['crowd']}, answer {s['probability']}, forced {s['forced']}, error {s['error']}, {s['tokens']} tokens")
        print("   ", s["rationale"][:300])
"""),
    md(r"""
## Full run
The three thinking-off runs take minutes; the thinking runs roughly 40 minutes (2B), 1.5 hours (4B) and 3 hours (9B). Rerun this cell if it stops: finished rows are skipped.
"""),
    code(r"""
for model, mode in RUNS:
    t0 = time.time()
    run(model, mode)
    print(f"== {model} {mode} finished in {(time.time() - t0) / 60:.0f} min\n")
"""),
    md(r"""
## Quick look (no outcomes)
"""),
    code(r"""
import numpy as np
for d in sorted((EXP / "outputs_v2").iterdir()):
    path = d / "forecasts.jsonl"
    if not path.exists():
        continue
    recs = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    for arm in ("with_hn", "no_hn"):
        rr = [r for r in recs if r["arm"] == arm]
        ss = [s for r in rr for s in r["samples"]]
        ok = [s for s in ss if s["probability"] is not None]
        moves = [abs(np.mean([s["probability"] for s in r["samples"] if s["probability"] is not None]) - r["crowd"])
                 for r in rr if any(s["probability"] is not None for s in r["samples"])]
        print(f"{d.name:<22}{arm:<8} rows {len(rr):>3} | parsed {len(ok)}/{len(ss)} | forced {sum(s['forced'] for s in ss)} | "
              f"mean move {np.mean(moves) if moves else float('nan'):.3f} | moved 5+ pts {sum(m >= 0.05 for m in moves)}")
"""),
    md(r"""
## Send the outputs back
In a terminal, run these one at a time:

`cd ~/Consensus-building`

`git add experiments/small_model_hard_numbers/outputs_v2`

`git commit -m "Small-model hard-number test: second run outputs"`

`git pull --no-edit origin claude/project-thread-2bmjvz`

`git push origin claude/project-thread-2bmjvz`
"""),
]


def write(cells, name):
    nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3.12 (teacher vLLM)", "language": "python",
                                                     "name": "teacher-vllm"}, "language_info": {"name": "python"}},
          "nbformat": 4, "nbformat_minor": 5}
    for i, cell in enumerate(nb["cells"]):
        cell["id"] = f"cell-{i:02d}"
    path = ROOT / "notebooks" / name
    path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print("wrote", path)


def main():
    write(CELLS, "small_model_hard_numbers_jupyterlab.ipynb")
    write(CELLS_V2, "small_model_hard_numbers_v2_jupyterlab.ipynb")


if __name__ == "__main__":
    main()
