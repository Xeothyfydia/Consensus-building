# Teacher rationales: distil a reasoning model's written forecasts into a small student

**Result (Dec 3, 2026): null. The teacher does not beat the crowd, so the student step was not run. See [REPORT.md](REPORT.md).**

## Why

Every small model trained on outcomes alone has failed to beat the crowd on the 150-question test:
scalar and direction-head LoRAs on Qwen2.5-0.5B and Qwen3.5-2B/4B/9B, and the earlier
generative teacher-LoRA arms in `experiments/teacher_lora/` (33 to 57 hand-written teacher labels,
test Brier 0.155 to 0.157 against the crowd's 0.15344). The only thing that has helped is recalibrating
the crowd (Platt, 0.15150). With 500 training questions, a binary outcome is too weak a signal to teach
a small model *why* a crowd is wrong.

Two questions follow, in order:

1. **Can a strong reasoning model, given the same inputs and writing out its reasoning, beat the crowd
   at all?** If a 27B reasoning model cannot, a 2B student trained to imitate it will not either. This is
   a cheap go/no-go check on validation.
2. **If it can, does a small student trained on its written rationales keep that skill?** The student
   learns from about 2,000 written rationales (4 per training question) instead of 500 outcomes or
   57 hand labels.

## Design

| | |
|---|---|
| Splits | unchanged: 500 train / 100 validation / 150 test, families never cross splits |
| Teacher | largest Qwen3.5 that fits the A40, tried in order: 27B-FP8, 27B-GPTQ-Int4, 35B-A3B-GPTQ-Int4, 9B. Weights pinned to the last Hugging Face revision **before 2026-03-16**, the earliest forecast date in any split, so the teacher cannot have seen any outcome or later news |
| Teacher input | crowd probability and source, question, resolution rules, verified pre-forecast background, forecast date (`common.user_prompt`). Never the outcome |
| Teacher output | private thinking, then a visible `RATIONALE:` (at most 120 words) and `PROBABILITY:` |
| Samples | 4 per question, temperature 0.6; the forecast is their mean in log-odds |
| Go/no-go | on validation, the teacher (or halfway between it and the crowd) must beat the raw crowd on both overall and family-weighted Brier. The family bootstrap interval is reported alongside |
| Student | Qwen3.5-2B (chat model, revision pinned the same way) with LoRA, supervised on the visible rationale and probability (no thinking). Arms: **all** teacher answers; **filtered**: only answers whose probability scored at least as well as the crowd on that training question (outcomes used for training only); **prob_only** control: the teacher's probability without the rationale, to test whether the written reasoning is what helps |
| Selection | validation picks the arm and epoch; test is scored once at the end, for the teacher and the chosen student together |
| Report | overall, political, nonpolitical and family-weighted Brier; family-bootstrap interval vs the crowd; direction accuracy of moves vs crowd-implied |

Validation domains are tagged in
`training_data/simple_forecasting_v1/verification/validation_family_domains.json` (6 political families,
72 questions; 28 nonpolitical, 28 questions). Two families dominate validation (Brazil's elections, 39
questions; US-Iran, 28), so the family-weighted number and the interval matter more than the overall.

## Files

| File | What it does |
|---|---|
| `common.py` | prompt, answer parser, aggregation and scoring shared by both notebooks |
| `make_notebooks.py` | writes the notebooks; edit cells here, then rerun it |
| `../../scripts/setup_teacher_env.sh` | one-time vLLM environment and the "Python 3.12 (teacher vLLM)" kernel |
| `../../notebooks/teacher_rationales_jupyterlab.ipynb` | step 1: teacher on validation (go/no-go), then train, then (at the end) test |
| `runs/<run>/` | exported teacher answers (no thinking, no outcomes) and summaries, small enough to commit |
| `../../notebooks/train_student_on_rationales_jupyterlab.ipynb` | step 2: student LoRA (Qwen3.5-2B, kernel "Python 3.11 (Qwen3.5)") on the teacher's answers, arms all / filtered / prob_only, chosen on validation, test once |
| `student_runs/<run>/` | exported student summaries and answers (no adapters) |

## Steps on the JupyterLab server

1. `git fetch origin` and check out this branch (see the thread for exact commands).
2. `DATA_ROOT=/opt/teacher bash scripts/setup_teacher_env.sh` (once; reinstall if `/opt` was wiped).
3. Open `notebooks/teacher_rationales_jupyterlab.ipynb` with the "Python 3.12 (teacher vLLM)" kernel and
   run through Part A. Paste the table.
4. If Part A says go, run Part B (training rationales), export, commit and push the `runs/` folder.
5. Train the student (step 2 notebook), choose on validation, then run Part C and the student's test
   scoring once.
