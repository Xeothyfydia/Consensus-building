# Project handover (4 December 2026)

This document is for a model or person picking up the project with no prior context. It describes the goal, where every piece of data and code lives, every experiment run so far (including the null results), the rules the project owner has set, and what was left unfinished. All work was stopped on 4 December 2026 for the handover; nothing is running.

Where this file disagrees with older READMEs on `main` (for example the top of `README.md`, which describes the November 2026 ForecastBench pilot), this file is newer.

---

## 1. Goal

Beat the crowd. Prediction-market prices (Kalshi, Polymarket, Manifold) are the crowd forecast. The project tries to find information, or train a model, that improves on the crowd probability for a question **at a given point in time** (a "checkpoint"), scored by Brier against the real outcome.

Two framings have been used:

1. **Single cutoff** (`training_data/simple_forecasting_v1/`): one forecast date per question, crowd price at that date, a short background pinned before it.
2. **Multi-checkpoint** (`training_data/multi_checkpoint_v1/`, the current focus): each event gets a dated timeline of material changes and 3 to 5 checkpoints through its life. At a checkpoint the model sees the question, the rules, a short pinned background, the timeline entries at least 24 hours older than the checkpoint, and the crowd price at that time. The target is a log-odds shift to the crowd, scored by Brier.

Baselines to beat on every comparison: **raw crowd**, and **Platt scaling** of the crowd fitted on train.

**Main finding so far.** The crowd is very hard to beat with text. The only things that have beaten it on fresh, pre-registered data are:
- **hard numbers** (dated data series against the question's threshold) on numeric questions, and
- **state facts** (dated polls, ratings, filings, official records) on non-numeric questions.

Both gains are real but small, about 0.005 to 0.012 Brier. No trained model (LoRA of any size, teacher distillation) has beaten the crowd.

---

## 2. Standing rules from the project owner

Follow these unless the owner says otherwise.

1. **Every future dataset must include state facts and hard numbers per row.** This covers new checkpoints, new splits, and any teacher, student or LoRA training data. Numeric questions get dated hard numbers; non-numeric questions get dated state facts, each with a publication date.
   - Leak rule: keep a fact only if it was published before the row's cutoff, or on the cutoff day with a note that it came first. Drop gatherer notes. Drop the summary if any fact was dropped.
   - Run a second leak scan of notes and values for later dates. It caught 2 leaks the date check missed.
   - Code: `experiments/crowd_mistakes/checkpoints/build_cp_state_facts.py` (has `--strip-late-source-dates`) and `experiments/crowd_mistakes/teacher_facts/build_teacher_facts.py`, both on branch `claude/project-thread-ai1ufp`.
   - Caveat: on `us-midterms-2026`, state facts made forecasts **worse** (+0.0097). Keep them there as data only, not as a forecasting rule, until retested.
2. **Keep the single-cutoff validation set and the frozen epoch-2 follow-up set unchanged.** Never move families into or out of them. The multi-checkpoint rebalancing was built to respect this.
3. **Report every result four ways:** overall, political, nonpolitical, and family-weighted. For checkpoint data, also report event-weighted results and results by checkpoint position. Use family-bootstrap (or parent-event) confidence intervals.
4. **Do not use the device `seer-sep-for-improvement-2-0`.** It is a different computer, not the owner's for this work.
5. **Push all work to GitHub.** Nothing should live only on a server or a local disk.
6. Keep looking for more ways to improve forecasts.

Working practices that have held up:
- **Pre-register and freeze before scoring.** Write the scorer and commit the forecasts before joining labels. Label files are named `*_DO_NOT_PROMPT*` and must never reach a prompt.
- **Blind forecasters one row at a time.** Use `next_row.py`, which gates in forecast-date order. Mixing rows from the same story with different dates in one batch leaked later information in an early run (72 of 250 rows exposed).
- Slices picked after seeing scores (for example "skip crowds above 90%") are hypotheses. They need a fresh test before anyone relies on them.

---

## 3. Machines, access and environment notes

| Where | What it can do | Notes |
|---|---|---|
| Cloud Claude sessions | Kalshi trade API, Polymarket CLOB/gamma, Manifold API, federalreserve.gov, GitHub | Cannot reach web.archive.org (TLS tunnel closes), Wikipedia (rate-limited), FRED, EIA, most news sites; Metaculus returns 403. WebFetch budget is about 100 per hour. |
| Owner's Windows PC `D23007771`, folder `C:\Users\nminsong\Downloads\Claude Code` | Wikipedia, Wayback, FRED, EIA. Used through Remote Control for all fact and hard-number gathering. | Run Python as **`python -X utf8 script.py`**. PowerShell is blocked by policy, so use Git Bash. curl needs `--ssl-no-revoke`. No GitHub credentials, so the owner attaches files to the thread or pushes from elsewhere. Device folder staging was denied by a permission rule after Remote Control. |
| JupyterLab GPU server (`forecasting-lora-training-0`) | A40 46 GB, CUDA 12.2 driver. Repo at `~/Consensus-building` (HTTPS with a fine-grained token). Reaches Wikipedia, web.archive.org, bis.org, huggingface.co, GitHub. | `~` is `/home/jovyan`, a full 5 GB volume; `/` has 1.8 TB but is wiped on restart. Container RAM limit is 8 GB (vLLM `torch.compile` gets OOM-killed silently; use CUDA-graph mode without compile, or `enforce_eager=True`). Newest usable stack: torch 2.10 cu12.8 + vLLM 0.19.1. Running a notebook dirties the repo, so pull with `git checkout -- notebooks/ && git pull`. `work/` is gitignored, so server pushes need `git add -f` (and `(git add -f work/multi_checkpoint/wiki_screen_failed || true)`, since that folder may not exist). Give the owner server commands **one per code block**; they once pasted a token at a password prompt. |
| Kaggle / Colab | Used by a parallel workstream (section 6) for small Qwen2.5 runs | `notebooks/evaluate_schema_constrained_forecasts.ipynb` |

Server environments (rebuild if `/opt` is wiped):
- Qwen3.5 LoRA: `DATA_ROOT=/opt/qwen35 bash scripts/setup_qwen35_env.sh` → kernel "Python 3.11 (Qwen3.5)".
- vLLM teacher / small models: `scripts/setup_teacher_env.sh` with `DATA_ROOT=/opt/teacher` → kernel "Python 3.12 (teacher vLLM)". Set `SETUPTOOLS_USE_DISTUTILS=local`.
- Model revisions are pinned to the last Hugging Face revision before **2026-03-16**, the earliest forecast date in any split, to limit outcome leakage.
- Multi-checkpoint server worktree: `git worktree add -f -B <branch> /tmp/mc-pilot origin/<branch>`, recreated after restarts.

---

## 4. Branches, pull requests and merge order

`main` holds the single-cutoff dataset and the parallel teacher-LoRA workstream (PRs #2, #3, #4, #7 to #11, all merged). The multi-checkpoint and crowd-beating work sits on four unmerged branches:

| Branch (head) | PR | Content |
|---|---|---|
| `claude/project-thread-2noj61` (8fc635e) | **#6** → main | Multi-checkpoint dataset, all builders, official-release timelines, expansions, split balancing |
| `claude/project-thread-2bmjvz` (2cd2be8) | **#5** → `2noj61` | Low-compute checkpoint models (step 1 and 2), hard-number rounds 1 to 3, where-it-helps breakdown, small-model hard-number test |
| `claude/project-thread-ai1ufp` (11f328b) | **#1** → main | Zero-shot Claude tests (background, long background, timeline, mispricing, expert views), crowd-mistakes five-items test, state-facts tests 1 to 4, teacher-facts gathering (150 of 600) |
| `claude/project-thread-674b1r` (10269e7) | none | Teacher-rationale distillation (null), `experiments/teacher_rationales/REPORT.md` |
| `claude/project-thread-3a8hci` | this PR | This handover |

**Merge order: PR #6 first, then PR #5** (PR #5's base is the `2noj61` branch; after #6 merges, retarget #5 to `main`). Then PR #1. Then open a PR for `674b1r` if you want it on main.

A trial merge of all four branches onto current `main` (done 4 Dec 2026) was clean, except one trivial conflict when adding `674b1r`: `scripts/setup_teacher_env.sh` differs only in its file mode (executable bit). Keep it as `100755`.

Project shared folder (`/mnt/project-files/` in the Claude project) holds copies of some step-1/step-2 results and hard-number round-2 inputs. The repo branches are the source of truth.

Progress slide deck (checked against the repo on 3 Dec): https://claude.ai/artifact/WrMg6sD1R3bU4q6N3ZF6CT
Multi-checkpoint design doc: https://claude.ai/artifact/1VeP3KV6qLBZYiGQmmUR4x

---

## 5. Datasets

### 5.1 Single-cutoff set (`main`, `training_data/simple_forecasting_v1/verification/`)

- Verified split records: **train 500, validation 100, test 150**. Families: 256, 34 and 121. The test set was expanded from 102 to 150 on 30 Nov 2026.
- **Epoch-2 follow-up** (`epoch2_followup_test.jsonl`, 40 questions) is frozen.
- Per question: market title as the question, rules text, crowd = last hourly bid/ask midpoint at or before the cutoff (spread ≤ 0.10), a pinned pre-cutoff Wikipedia revision as background, and native settlement as the outcome. Payload `.bin` files are force-added under `work/`.
- Family domains (political/nonpolitical): `train_family_domains.json`, `validation_family_domains.json`, `test_family_domains.json`.
- Verifier: `verify_simple_forecasting_events.py`. On Windows run it with `python -X utf8`. It passed on main at cdf4187 (150 test, 0 failed reviews).
- Reference scores, single-cutoff **test**: crowd overall .15344, political .15781, nonpolitical .14611, family-weighted .15146. Platt .15150 / .15521 / .14528 / .15035. Validation crowd .15784; Platt is *worse* than crowd on validation (.15930). Train crowd .13901.

### 5.2 Multi-checkpoint set (`claude/project-thread-2noj61`, `training_data/multi_checkpoint_v1/`)

Read `training_data/multi_checkpoint_v1/README.md` on that branch for the full history. In short:

- **Checkpoints:** at 10/30/50/70/90% of `[max(market open, bound − 180 d), bound − 1 d]`, snapped to 00:00 UTC, at least 7 days apart, at least 3 per event. Crowd = last daily price ≤ 7 days old.
- **Prompt cap:** 2,048 tokens per checkpoint (about 25 timeline entries).
- **Timelines:**
  - Daily Wikipedia revision sentence diffs (`fetch_wiki_revision_diffs.py`, runs off-cloud; `--min-edit-days 5` screens pages first).
  - Official releases (`fetch_official_releases.py`): Fed statements, minutes and speeches; BLS and BEA first prints via Wayback; BIS central-banker speeches.
  - Filters drop boilerplate, rewordings, reverts, hindsight wording and future-dated facts.
- **Usable event:** at least 3 checkpoints with 5 or more entries.
- **Current state (8fc635e): 440 usable events, train 286 / validation 88 / test 66**, balanced across 8 categories (`family_categories.json`, `balance_splits.py`, moves logged in `split_moves.json`). Single-cutoff families never move.
- **Extensions:**
  - Validation extension: 18 usable nonpolitical events from new families, validation only (`find_validation_extension.py`).
  - Expansion batches 1 to 3 (`find_expansion_events.py`, `--batch2`, `--batch3`).
  - A page edited on 5+ days before the middle checkpoint predicts usability (93%).
- **Rebuild:** `python3 build_multi_checkpoint_pilot.py --set full` (about 2 min). It needs the diffs in `work/multi_checkpoint/wiki_diffs_v2/` and `official/*.jsonl`. Outputs go to `full/{timelines,checkpoints}.jsonl`, `coverage.json` and `leak_audit_DO_NOT_PROMPT.json`. Outcomes are in `*_labels_DO_NOT_PROMPT.json`.
- **Known gaps:**
  - Test is election-heavy (18 of 47 families).
  - Validation and test have few central-bank families: banks with good BIS coverage are used up, and **Brazil, Mexico, Russia, Colombia (and Sweden) have no usable BIS speeches**, so they need press-release scrapers.
  - Elections dominate by checkpoint count (51/41/55%); use family-weighting.
  - `us-midterms-2026` is about 60% of the early train checkpoints.
- **Not yet done:** no state facts or hard numbers have been added to the multi-checkpoint dataset as a whole (rule 1 requires this for future data). Pinned background is still empty.

---

## 6. Experiments and results

All Brier differences are forecast minus crowd (negative = better than crowd). The bracketed numbers are 95% intervals.

### 6.1 Trained models on the single-cutoff set (all null)

| Experiment | Result |
|---|---|
| Scalar-head LoRA, Qwen2.5-0.5B (`notebooks/train_scalar_lora_jupyterlab.ipynb`) | test .15429 vs crowd .15344; beat crowd in 16% of family bootstraps |
| Size sweep, Qwen3.5 2B / 4B / 9B | 2B .15670; 4B and 9B fell back to crowd (no epoch beat crowd on validation) |
| Direction head (up/hold/down, ±0.5 log-odds, penalty 0.02, `ALLOW_HOLD`) at 0.5B/2B/4B/9B | Centred direction skill ≈ 0 at every size, intervals ±6 to 8 points. The models only learn a split-dependent base-rate tilt. |

Conclusion: the only learnable signal is crowd calibration (Platt), not question content. The bottleneck looks like data, not scale.

### 6.2 Zero-shot Claude with more context (`ai1ufp`, `experiments/zero_shot_background/`, all null)

| Test | Result (test Brier, crowd .15344, Platt .15150) |
|---|---|
| With vs without background (RESULTS.md) | .15340 vs .15296. Background adds nothing; it is thin and already priced in. |
| 2,000-token background (FOLLOWUPS.md) | .15562 vs crowd .15586 on clean rows. No gain. |
| Timeline on the 146-checkpoint pilot | timeline .22864, none .22752, crowd .23183, Platt .21866 |
| Mispricing prompt (MISPRICING.md) | Worse: .15909 vs crowd .15586 |
| Expert views (EXPERTS.md) | .15191, −0.0015 [−0.0079, +0.0034], not significant. When experts disagreed with the crowd, the crowd was right 61% of the time. |

### 6.3 Crowd-mistakes items (`ai1ufp`, `experiments/crowd_mistakes/RESULTS.md`)

Five items were added one at a time to the blinded zero-shot setup. Test Brier for each:

| Item | Test Brier |
|---|---|
| Market behaviour | .15501 |
| Linked markets | .15431 |
| **Hard numbers** | **.14682** |
| Base rates | .15536 |
| Rule edge cases | .15547 |

Only hard numbers showed signal. Combining linked markets, hard numbers and base rates beat the crowd, but a checkpoint check (349 rows) showed all of its gain came from hard numbers. "Hard numbers where present, else crowd" beat the combination.

### 6.4 Hard numbers on checkpoints (`2bmjvz`, `experiments/multi_checkpoint_step2/`) — positive, small

| Round | Rows | Result vs crowd |
|---|---|---|
| Round 1 | 84 numeric rows, 17 events | train −.0138, test −.0854 (both significant) |
| Round 2 (fresh, pre-registered, frozen 7dc1ec6) | 310 rows, 69 events | train **−.0125 [−.0235, −.0016]**; test −.0115 (not significant) |
| Round 3 (32 brand-new events, frozen a22092a) | 156 rows | −.0068 [−.0148, +.0014] (just touches 0); halfway-to-crowd −.0048, significant |
| Pooled fresh rounds 2 and 3 | 466 rows, 101 events | **−.0107 [−.0211, −.0011]** |

**Where it helps** (`where_it_helps/README.md`, post hoc):
- Company figures (deliveries, users): −.065, with 23 of 28 moves right.
- Crowd between 30% and 70%: −.027.
- Macro data and central banks: about −.01 each.
- Market prices and noisy government counts: no gain.
- **Moving off crowds above 90% hurts** (+.018; 3 of 15 moves right). Skipping crowds above 90% or below 10% would give −.0162, but this is post hoc and needs a fresh test.

Use a fixed rule ("hard numbers where present, else crowd"). Learned blend weights were unstable.

### 6.5 Low-compute checkpoint models (`2bmjvz`, `experiments/multi_checkpoint_step1/`) — null

- Platt, horizon-Platt, price-path logistic and GBM were run with leave-one-family-out CV. CV picks the maximum penalty, which is the crowd.
- Horizon-Platt: CV −.0004, test −.0023, both not significant.
- Days to the scheduled deadline adds nothing.
- The crowd price path holds no cross-family edge.

### 6.6 State facts on non-numeric checkpoint rows (`ai1ufp`, `experiments/crowd_mistakes/checkpoints/`) — positive, small

| Set | Rows | Result |
|---|---|---|
| Midterm pilot | 123 | **+0.0097, worse** (moves toward R in a D year) |
| Other rows | 142 | −0.0039, fragile |
| Fresh retest (pre-registered) | 145 | −0.0050 [−0.0108, +0.0003], narrowly failed |
| Third set (mid-priced, frozen b2989de) | 117 | **−0.0083 [−0.0162, −0.0002], passed**; political −0.0109 |
| Fourth check (unused Polymarket siblings, frozen 782a67a) | 122 | **−0.0115 [−0.0219, −0.0017], passed**; family interval also below 0. Gain = correct downward moves on long shots. |
| Pooled | 526 | −0.0069, significant |

Linked-market rescaling (mutually exclusive groups summed to 1) was null on 1,482 rows and is retired.

Untested add-on ideas from the gathering:
- Flag partisan or outlier polls and add an average without them.
- Rule-derived numbers.
- A snapshot of model or market odds at the cutoff (FedWatch, Qc125/338) as its own field.
- A staleness field (days from the newest fact to the cutoff).
- A Wikipedia poll-table scraper.

### 6.7 Teacher-rationale distillation (`674b1r`, `experiments/teacher_rationales/REPORT.md`) — null

- Qwen3.5-27B-FP8 teacher on vLLM, thinking on.
- **v1 prompt** on validation: teacher .17836 and halfway .15576 vs crowd .15784. The gain was political only, mostly Brazil. It over-rode near-certain crowds using stale background.
- **v2 prompt** ("a confident crowd likely knows newer data"): ≈ crowd.
- Clean check, **v1 on 500 train questions**: teacher .14630, halfway .14150, pre-registered `halfway_10_90` .14163 vs crowd .13901 (worse). Direction accuracy .291 vs .374 crowd-implied.
- The student SFT step was **not run**. Notebooks exist: `notebooks/teacher_rationales_jupyterlab.ipynb` and `notebooks/train_student_on_rationales_jupyterlab.ipynb` (set `PROMPT_VERSION` to match the teacher data).

### 6.8 Small models with hard numbers (`2bmjvz`, `experiments/small_model_hard_numbers/`) — first run invalid

- Setup: the same 550 hard-number rows go to Qwen3.5 2B, 4B and 9B, with and without hard numbers. Reference: Claude with hard numbers −.0148 vs crowd (.2021 vs .2168, event-weighted).
- **Run 1 is invalid.** Most answers hit the 6,144-token cap mid-thinking. The Qwen3.5 chat template puts `<think>` in the prompt, so the parser did not see the thinking as unfinished and read a draft probability. Detect unfinished thinking by a missing `</think>`.
- As scored, none beat the crowd; 4B with minus without hard numbers was −.008 (96% of resamples).
- **Run 2 is built, not run** (see section 7).

### 6.9 Parallel workstream on `main`: frozen claim-count coverage test (`experiments/teacher_lora/`)

This work ran separately, mostly from Kaggle and Colab with Qwen2.5-3B-Instruct.

**The rule:** show evidence only when a packet has 2 or more dated in-window claims, and move ±0.1 log-odds or hold. The crowd snapshot is the cutoff minus 21 days.

| Batch | Questions | Coverage rule | Crowd | Other |
|---|---|---|---|---|
| Fresh batch 1 | 23 | .2800 | .2776 (better) | constant shift .2605 |
| Fresh batch 2 (all) | 92 | .2065 | .2081 | |
| Fresh batch 2, multi-claim slice | 30 | .1761 | .1822 | |

- A news-trained LoRA (`news_training.zip`, 70 labelled questions) changed **no** decisions versus the untrained rule on batch 2.
- **Fresh batch 3** (48 questions, only 8 multi-claim) is built and pinned (`experiments/teacher_lora/fresh_batch_3/`) but has **not been scored**. On its own it has low power; pool it with batches 1 and 2.
- Claim-count labels (`claim_count_labels/`) are 93% hold, which is a known weakness.

---

## 7. Unfinished work (in suggested priority order)

1. **Merge the open PRs:** #6, then #5 (retarget to main), then #1. Then decide whether to PR `674b1r`.
2. **Small-model hard-numbers run 2** (`2bmjvz`).
   - On the server, run `cd ~/Consensus-building`, then `git checkout -- notebooks/ && git pull --no-edit origin claude/project-thread-2bmjvz`.
   - Open `notebooks/small_model_hard_numbers_v2_jupyterlab.ipynb` and run it. It uses `run_model_v2.py` and has two settings: `nothink`, and thinking with a 4,096-token budget followed by a forced answer. It takes about 5 to 6 hours.
   - Push `experiments/small_model_hard_numbers/outputs_v2/`.
   - Score with `python -X utf8 score.py outputs_v2` from `experiments/small_model_hard_numbers/`. The primary comparisons are pre-registered: with minus without hard numbers, and with hard numbers minus crowd.
3. **Fresh test of the "leave crowds above 90% / below 10% alone" rule** for hard numbers, on new rows. Pre-register it.
4. **Teacher-question fact gathering** (`ai1ufp`, `experiments/crowd_mistakes/teacher_facts/`).
   - Done: 150 of the 600 teacher questions (chunk 1 of 4, `qt001`–`qt150`, 998 leak-filtered facts).
   - Not done: train 151–500 and all 100 validation questions.
   - Gathering instructions are in `gathering/rc_instr_teacher_head.txt` and `rc_teacher_chunk_{2,3,4}.txt`; they are run through Remote Control on the Windows PC. Extract with `gathering/extract_teacher.py`. Then run `build_teacher_facts.py` (leak filter plus prompt formatter) and the second leak scan (`leak_scan.txt`, `scan_ok.json`).
5. **Teacher retraining, on hold.** The owner's instruction (3 Dec): rerun the teacher with the facts only once they have been added to more data. If the teacher then beats the crowd, train the student. The fact files have not yet been handed to the teacher notebooks.
6. **Per-category volatility sheet (idea, not started).** A short sheet per category on how much things usually move, built only from data before each checkpoint. Examples: the typical month-to-month change in CPI or unemployment, how often each central bank surprised pricing a week out, and how far each company usually beats its guidance. It would supply "distance to threshold in typical moves" and carry the over-90% rule. Suggested trigger: if small models gain little from raw hard numbers, test this next, pre-registered like rounds 2 and 3.
7. **Central-bank press-release scrapers** for Brazil (BCB), Mexico (Banxico), Sweden (Riksbank), Russia (CBR) and Colombia (BanRep). These are needed to give validation and test more central-bank families. Reserve Bank of New Zealand and Bank of Israel were also thin. Plug them into `fetch_official_releases.py` and `official_sources.json`.
8. **Add state facts and hard numbers to the whole multi-checkpoint dataset** (rule 1). Fill the empty pinned background.
9. **Score fresh batch 3** on the coverage-rule workstream, pooled with batches 1 and 2.

---

## 8. Quick orientation for a new agent

1. Read this file, then `training_data/multi_checkpoint_v1/README.md` on `2noj61`, then `experiments/multi_checkpoint_step2/RESULTS.md` on `2bmjvz`, then `experiments/crowd_mistakes/RESULTS.md` on `ai1ufp`.
2. Any new test should:
   - pick fresh rows that no earlier test has used;
   - commit the selection and scorer first;
   - gather facts or numbers with leak filtering;
   - run blinded forecasters one row at a time;
   - freeze the forecasts in a commit;
   - only then score against the labels, reported overall, political, nonpolitical and family-weighted.
3. Expect null results from anything that only adds general text, base rates or a model's own reasoning. The crowd already prices that in. What it misses is the specific latest number or dated fact against the specific threshold.
