# Forecasting from crowd prices and dated evidence

**Experiment record, 10 December 2026.** On 499 validation checkpoints, the evidence-enriched teacher achieved Brier **0.15896**, compared with **0.16312** for the crowd and **0.16322** for the original teacher. The gain over the crowd was +0.00416, with a family-bootstrap interval of [+0.00138, +0.01049]. The gain was larger on nonpolitical questions. This is evidence for giving a forecaster better inputs. A student that reliably reproduces the gain on held-out events remains the end goal.

## Goal, data and scoring

At a given historical checkpoint, can a model make a more accurate probability forecast than the market? Inputs include the binary question, resolution rules, dated background, eligible timeline, and the crowd price for **Yes**. The teacher supplies a probability and explains why the evidence warrants moving from the price or staying with it. The intended student learns that judgment. Raw crowd and train-fitted Platt scaling are the original baselines.

The single-cutoff collection has 500 training, 100 validation and 150 test questions, with a separate frozen 40-question epoch-2 follow-up. The multi-checkpoint collection has 2,071 training, 499 validation and 443 test checkpoints. One event can contribute several dates, and one family can contain many related events. The separate 600-question teacher-facts collection began with 998 facts for the first 150 questions at handover. Counts from these collections are not interchangeable.

Brier is the mean squared error of the probability against the binary outcome; lower is better. In the main text, positive **gain** means comparator Brier minus model Brier. The historical tables in the appendices preserve their original signs. Equal checkpoints, equal events, and equal families answer different questions. The project reports political and nonpolitical slices, checks parse failures and clusters bootstrap draws by family to account for dependence.

## How evidence and forecasts were produced

Researchers sought measurements tied to the resolution condition, including polls, historical election returns, official releases, filings, benchmark scores, and dated schedules. For later enrichment, each source had to be available before both the crowd quote and the checkpoint. Dates of observation, publication and availability need separate checks. A dated event-specific fact could serve as fallback. A search without usable evidence still received a disposition.

Forecasters were blinded to outcomes and later checkpoints. Forecasts and scoring rules were frozen before joining labels. An early mixed-date batch exposed 72 of 250 rows to later story information; this motivated chronological, one-row-at-a-time blinding. A second scan of notes and values caught leaks missed by publication-date filtering. The project kept the original validation split and frozen follow-up intact. [Handover and original protocols](https://github.com/Xeothyfydia/Consensus-building/pull/12)

## Chronology and decisions

1. **Single-cutoff and early checkpoint tests.** LoRA training, teacher distillation, longer background, mispricing instructions and expert views did not reliably beat the crowd. Numeric series tied to a threshold and dated state facts showed small gains on fresh tests, roughly 0.005–0.012 Brier. State facts worsened the U.S. midterm pilot by 0.0097. Appendix A records each attempt, including the original 27B teacher, student variants, and the failed or borderline replication tests.
2. **Small-model run 2.** Run 1 was invalid because the parser read unfinished thinking at the token cap. The replacement compared Qwen3.5 2B, 4B and 9B with thinking off or a 4,096-token thinking budget; two samples per evidence arm on 550 checkpoints. The A40 run recovered from a pod interruption, host-memory pressure and a full home-volume model cache. All six configurations finished. The 9B budget model with hard numbers scored 0.2098 versus crowd 0.2168 and without numbers 0.2177. Its point estimate improved, but the overall interval against the crowd included zero. All 1,100 samples in each 9B arm parsed. The 2B budget arm had the greatest parsing loss. Appendix B gives the complete six-configuration results. [Forecasts](https://github.com/Xeothyfydia/Consensus-building/commit/b708d97) · [Scoring report](https://github.com/Xeothyfydia/Consensus-building/commit/276b74f)
3. **9B representativeness and new political evidence.** Only 25 of the 550 checkpoints were political, covering five events and four families. The project examined checkpoints after the 9B revision dated 2 March 2026 and designed a separate family-mix comparison. The new run included 162 nonpolitical and 90 political checkpoints; its raw political share was 35.7%. Scoring at the full dataset’s 62% political checkpoint share requires explicit weighting. Equal-family scoring was requested separately. The first predictions were pushed. Later searches produced a 23-checkpoint follow-up and three supplemental changed checkpoints; the other 64 retained their frozen first predictions. The follow-up hit a vLLM engine initialization failure and moved toward a Jupyter export workflow. A completed paired score for those 26 is unconfirmed here. [Family-mix results branch](https://github.com/Xeothyfydia/Consensus-building/tree/codex/family-mix-9b-results)
4. **Teacher and evidence reforecasting.** Personal teacher forecasts were requested for all 2,071 train and 499 validation checkpoints. Evidence workers gathered sources; the forecaster made the judgments. Of the 499 validation checkpoints, 10 originally had hard numbers. The remaining 489 were searched; follow-up comparisons included 366 enriched checkpoints and then 86 more, or 452 combined. The full-validation score below includes all 499, preserving the denominator. It measures the enriched teacher workflow; it is not a 27B or trained-student score.

| Validation scope | Checkpoints | Crowd | Original teacher | Enriched teacher | Gain vs crowd [bootstrap interval] |
|---|---:|---:|---:|---:|---:|
| Overall | 499 | 0.16312 | 0.16322 | 0.15896 | +0.00416 [+0.00138, +0.01049] |
| Political | 323 | 0.18119 | 0.18093 | 0.18003 | +0.00116 [+0.00038, +0.00602] |
| Nonpolitical | 176 | 0.12995 | 0.13073 | 0.12028 | +0.00967 [+0.00241, +0.01582] |

Against the original teacher the overall gain was +0.00427 [+0.00141, +0.01089]. The political gain over the original teacher was +0.00090 with an interval crossing zero. [Full validation scores](https://github.com/Xeothyfydia/Consensus-building/commit/5c792e6)

## Paired 2B baseline before fine-tuning

A 12-checkpoint Colab/Kaggle smoke test preceded a 148-checkpoint political training diagnostic. Every forecast parsed in both arms. The comparison isolates the prompt evidence change within each checkpoint. Its training-set results do not establish held-out student performance.

| Weighting | Crowd | Without hard numbers | With hard numbers | Gain vs crowd [interval] | Gain vs without [interval] |
|---|---:|---:|---:|---:|---:|
| Equal checkpoint | 0.10975 | 0.12254 | 0.11719 | −0.00744 [−0.02018, +0.07029] | +0.00535 [−0.01496, +0.10775] |
| Equal family | 0.25183 | 0.27512 | 0.16507 | +0.08676 [−0.00652, +0.25660] | +0.11005 [+0.00074, +0.28222] |

Hard numbers improved the base 2B versus itself on both point estimates. The crowd won under equal checkpoint weighting. Of 12 families, one Dutch government-formation checkpoint drove much of the equal-family advantage: omitting it reduced gain over crowd to +0.00805. The U.S. midterms family contributed 86 checkpoints across 51 events; omitting it changed checkpoint-weighted gain over crowd to +0.01303. A later audit corrected a Brazilian Senate event grouped under U.S. midterms. The numbers above retain the original grouping. [Paired 2B experiment](https://github.com/Xeothyfydia/Consensus-building/tree/codex/paired-2b-148)

**Probability polarity.** On two FL-26 checkpoints the 2024 House returns favored the Republican. The model’s rationale recognized this, but its numeric answers assigned 98.5% and 99.5% to a Democratic win. Asking explicitly for the probability of a Democratic win restored the 15.5% and 16.5% crowd probabilities. The outcome was No. A clean parse alone cannot detect this error.

**Fresh wording test.** On 12 fresh political checkpoints, original-with, original-without and explicit-without all parsed 12/12. Explicit-with parsed 11/12. On those 11 pairs, explicit wording reduced Brier from 0.37219 to 0.34116, a checkpoint gain of +0.03103 but a family gain of −0.02965. Without hard numbers, explicit wording worsened Brier from 0.36182 to 0.36741; checkpoint gain was −0.00559 and family gain −0.15660. The Ra’am exact-six-seats response repeated a poll sentence through the 384-token cutoff. With that missing probability allowed anywhere in [0,1], the all-12 gain could range from −0.04135 to +0.04198. The FL-26 fix did not establish a general wording improvement.

## Training data, CPU checks and outstanding work

| Integrated release | Train checkpoints with hard numbers | Change |
|---|---:|---|
| Original enriched 27B inputs | 747 / 2,071 | Exactly the intended 148 prompts changed. |
| CPU evidence expansion | 974 / 2,071 | 227 additional prompts: 110 statewide political, 71 House and 46 nonpolitical. |
| First international political audit | 1,107 / 2,071 | 133 of 143 accepted. National totals alone could not substantiate a regional sweep, and an election mandate was too indirect for early departure from office. |
| Prior integrated release | **1,235 / 2,071 (59.6%)** | Audited 37 more political and 168 nonpolitical checkpoints; 128 gained hard numbers and 17 gained dated context. |

Integrated coverage at that release is **553/1,252 political** and **682/819 nonpolitical**. Among the original priority group of 59 with neither type of evidence, 31 received hard numbers, three received dated context and 25 political searches yielded no qualifying evidence. All 30,022 rendered dated training timeline entries matched recorded sources available before the quote. That audit checks lineage and timing. Corrected family labels revealed Brazil elections and the WA-03 House primary across train and validation; ten train IDs are listed for exclusion when claiming strict family separation. At the 974-coverage milestone the pinned 27B tokenizer’s longest input was 4,360 tokens against a 5,120-token pilot input allowance. [148-prompt build](https://github.com/Xeothyfydia/Consensus-building/commit/3f588f0) · [International audit](https://github.com/Xeothyfydia/Consensus-building/commit/6a4669d) · [Integrated dataset and verification](https://github.com/Xeothyfydia/Consensus-building/tree/c37a0c1/experiments/teacher_cpu_preflight/training_quality)

**Research branch dispositions before final integration.** The international political researcher accounted for 272 assigned checkpoints: 257 numeric, 10 dated fallback and five Romanian premiership checkpoints withheld because the no-confidence vote and caretaker status made resolution timing ambiguous. The nonpolitical researcher completed 246: 213 numeric, 19 fallback, 14 unsuccessful. A U.S. House batch reported 130 candidate-total records and withheld 135 checkpoints for boundary review. These research counts overlap previously audited batches and must not be added to integrated coverage. [Political dispositions](https://github.com/Xeothyfydia/Consensus-building/commit/e486c3b) · [Nonpolitical dispositions](https://github.com/Xeothyfydia/Consensus-building/commit/6944652) · [House batch](https://github.com/Xeothyfydia/Consensus-building/commit/1025cf9)

**Stage reached.** Earlier 27B distillation was tested (Appendix A). A new evaluation on expanded, enriched data was deferred for dataset quality; CPU work prepared the new inputs and a 64-validation-checkpoint pilot. The new 27B forecast comparison and a successful held-out student result remain open. The evidence-backed result to carry forward is a small teacher advantage on validation, strongest on nonpolitical questions. Whether it transfers to a smaller model must be measured separately.

## Evidence integration and 27B pilot readiness, 10 December

The rebuilt training release contains **1,503 of 2,071 checkpoints with hard numbers (72.6%)**, up 268 from 1,235. Political coverage rose from 553 to **753/1,252 (60.1%)**; nonpolitical coverage rose from 682 to **750/819 (91.6%)**. Another 34 prompts gained dated context only. Of the remaining 568, 540 have a timeline, three have dated fallback alone, and 25 have neither. These are input-coverage counts, not new forecast scores.

Integration includes the corrected international batch 2 and batches 3–4, the entertainment batch, the 130 House checkpoints, and the subsequently pushed election-filing and returns batch through 13e5e6b. All 130 House rows gained hard numbers. Candidate vote counts were checked against the Clerk report, district labels against the question, and publication and availability against both checkpoint and crowd quote. The 135 boundary-review rows were not approved on the strength of the House batch. Election research continues separately. Five Romanian caretaker checkpoints remain flagged for resolution-rule adjudication. Relevance checks withheld indirect proxies such as a UN vote for leader-level talks and interparty presidential totals for intraparty nominations. Award years, ages and office-related ordinals alone do not count as quantitative evidence.

**Before the 27B pilot:** All 64 frozen pilot IDs match distinct validation records with system/user prompts. The updated training prompts peak at 4,360 tokens under the pinned 27B tokenizer; six exceed 4,096. The 64-row pilot uses its frozen validation inputs, so expanding the training inputs does not change those 64 forecasts' inputs. On a GPU, confirm the pinned model loads, run a short end-to-end smoke check with the intended context and generation budgets, verify a final numeric Yes probability and log any cutoff or forced answer, then run and save all 64 forecasts before joining labels. Report paired Brier against the crowd and the original teacher, parse coverage and family-bootstrap uncertainty. Decide on full teacher target generation and student training after the pilot. The remaining evidence gaps are documented and do not block this validation diagnostic.

## What the later experiments established

**Evidence coverage at the latest recorded search.** The integrated training release below has 1,503/2,071 checkpoints with hard numbers. A separate review of its 568 remaining checkpoint rows identified 97 events with zero integrated hard numbers. Through batch 23, researchers reported new evidence for 67 of those 97 events, leaving 30. This event count cannot be added to the integrated checkpoint count. Some findings are historical baselines, such as a candidate’s prior district vote total. They establish a measured fact while leaving its relevance to a different race for the forecaster to judge. The validation search reached 494/499 with qualifying numbers, leaving five Yemen checkpoints. The blind test search produced proposals for 443/443, including 30 upgrades. Those coverage milestones concern evidence availability. The published teacher Brier score at the top of this report comes from the earlier frozen forecast pass. [Training ledger](https://github.com/Xeothyfydia/Consensus-building/commit/a5eb60e) · [Validation audit](https://github.com/Xeothyfydia/Consensus-building/commit/e09bc9e) · [Test proposals](https://github.com/Xeothyfydia/Consensus-building/commit/d701229)

**Market history and expert context.** ProphetHacks described an agent that consulted historical calibration findings by category and time to close. This motivated two separate questions here. Does recent market movement add information to a teacher forecast? Does a simple correction to the crowd transfer across event families? In the 499-checkpoint validation replay, combining momentum with the teacher worsened Brier by about 0.00312. A narrower release-time replay of 15 pairs changed zero forecasts. The latter provides no estimate of an advantage from expert interpretation. [Momentum replay](experiments/prophethacks_validation/README.md) · [Release-time replay](experiments/release_price_pairs/README.md) · [ProphetHacks](https://www.prophetarena.co/research/prophethacks)

**Two-point calibration experiments.** The discovery screen covered 2,061 eligible training checkpoints from 426 events and 184 families after ten strict-family exclusions. It tested moving the Yes quote up to two percentage points toward or away from 50%, within eight market categories and three confidence bands. Gains below are crowd Brier minus adjusted Brier. Independent families, shared quotes and a fixed direction were essential because repeated dates from the same market can otherwise dominate the comparison.

| Experiment | Checkpoints / families | Checkpoint gain | Equal-family gain | Interpretation |
|---|---:|---:|---:|---|
| Sharpen all training quotes | 2,061 / 184 | −0.00128 | −0.00242 | Favorite status alone gave no useful adjustment. |
| Soften macro releases, training | 126 / 21 | +0.00828 | +0.00880 | Strongest discovery signal. |
| Same macro rule, separate validation families | 79 / 7 | −0.00407 | −0.00253 | Gain reversed. Only one validation quote was strictly later than the final macro training checkpoint. |
| Sharpen central banks, separate validation families | 30 / 3 | +0.00030 | +0.00408 | Only category positive under both weightings; family interval −0.00348 to +0.01112. |
| Same rule, archived 2024–25 Fed meetings | 47 / 16 | +0.00121 | +0.00120 | Helped at 15 meetings. September 2024 lost 0.03113 per checkpoint. Both pooled intervals included zero. |
| Same rule, ECB and Bank of England archive | 9 / 7 | +0.00116 | +0.00073 | Helped at the ECB and hurt at the Bank of England. Both pooled intervals included zero. |

The seven-category validation screen outside macro covered 420 checkpoints in 26 families. Election softening gained 0.00258 per checkpoint and lost 0.00246 per family. Companies and technology, culture and awards, geopolitics, government and politics, and markets and commodities lost under both weightings. [Complete category results](experiments/category_calibration/validation.csv)

**Within-bank replication.** Five more meetings brought the non-Fed analysis to 33 quotes across 12 distinct meetings. A quote was classified using the most recent effective rate change, with a pause after 183 days. Shorter one- and three-day horizons supplemented the original seven, 14 and 28 days. One ECB meeting crossed the pause boundary between quotes. During easing, ECB gains were +0.00181 per checkpoint and +0.00185 per family across three meetings. Bank of England gains were +0.00240 and +0.00208 across two. During tightening, ECB gains were +0.00463 and +0.00432, while UK gains were −0.00436 and −0.01578. The UK tightening quotes came from Manifold, while the ECB quotes came from Kalshi. Only one UK easing meeting qualified at the original horizons. The observations support further testing of easing; they provide insufficient evidence for an automatic adjustment in the 27B prompt. [Cycle results and horizon sensitivity](experiments/category_calibration/cycle_scores.csv) · [Calibration record](LEARNINGS.md)

**Hardware and endpoint.** A dual-T4 Kaggle smoke test produced a parsed 9B political follow-up answer after an out-of-memory failure during attention. The full 26-checkpoint paired score still requires verified outputs. The expanded teacher–student experiment was planned for one H100 under Slurm’s four-hour job limit, with CPU preparation and Kaggle smoke tests conserving the allocation. The outstanding scientific endpoint is a smaller trained model that improves held-out Brier against the crowd across independent families. The enriched teacher’s 499-checkpoint validation result remains the strongest completed result for that workflow.

## Appendix A. Original experiment ledger at the 4 December handover

This dated excerpt preserves the original sample sizes, failed runs, sign conventions and replication results. References to unfinished work refer to that handover date. [Source](https://github.com/Xeothyfydia/Consensus-building/pull/12)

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

## Appendix B. Frozen small-model v2 scoring report

The original report below uses model-minus-comparator differences, so negative favors the first forecast. [Source](https://github.com/Xeothyfydia/Consensus-building/commit/276b74f)

# Small-model hard-numbers run 2

Forecast commit b708d97. Each of the six configurations produced two samples per arm on 550 checkpoints. Within each arm the scorer averages parsed probabilities in log-odds space and uses the crowd if both samples fail. Differences below are Brier score differences. Negative values favor the first forecast. Intervals are paired 95% percentile intervals from 4,000 family bootstrap draws (seed 0). The first three scopes weight events equally and average checkpoints within events. The final scope also weights each family equally.

| Configuration | Scope | Rows / events / families | Crowd | With numbers | Without numbers | With − crowd [95% CI] | Without − crowd [95% CI] | With − without [95% CI] |
|---|---|---:|---:|---:|---:|---|---|---|
| 2B budget | Overall | 550 / 118 / 93 | 0.2168 | 0.2439 | 0.2378 | +0.0271 [+0.0145, +0.0385] | +0.0210 [+0.0027, +0.0410] | +0.0061 [-0.0120, +0.0254] |
| 2B budget | Political | 25 / 5 / 4 | 0.2234 | 0.2996 | 0.2511 | +0.0762 [-0.0368, +0.2281] | +0.0278 [+0.0000, +0.0537] | +0.0485 [-0.0667, +0.2212] |
| 2B budget | Nonpolitical | 525 / 113 / 89 | 0.2165 | 0.2414 | 0.2372 | +0.0249 [+0.0129, +0.0365] | +0.0207 [+0.0017, +0.0429] | +0.0043 [-0.0140, +0.0238] |
| 2B budget | Equal families | 550 / 118 / 93 | 0.2221 | 0.2462 | 0.2338 | +0.0241 [+0.0109, +0.0380] | +0.0117 [+0.0013, +0.0231] | +0.0124 [-0.0042, +0.0286] |
| 2B nothink | Overall | 550 / 118 / 93 | 0.2168 | 0.2694 | 0.2394 | +0.0526 [+0.0317, +0.0729] | +0.0225 [+0.0064, +0.0379] | +0.0300 [+0.0073, +0.0528] |
| 2B nothink | Political | 25 / 5 / 4 | 0.2234 | 0.2640 | 0.2576 | +0.0406 [+0.0028, +0.0730] | +0.0342 [+0.0147, +0.0545] | +0.0064 [-0.0448, +0.0394] |
| 2B nothink | Nonpolitical | 525 / 113 / 89 | 0.2165 | 0.2696 | 0.2386 | +0.0531 [+0.0308, +0.0738] | +0.0220 [+0.0049, +0.0388] | +0.0311 [+0.0076, +0.0548] |
| 2B nothink | Equal families | 550 / 118 / 93 | 0.2221 | 0.2681 | 0.2416 | +0.0459 [+0.0246, +0.0688] | +0.0195 [+0.0049, +0.0358] | +0.0264 [-0.0001, +0.0529] |
| 4B budget | Overall | 550 / 118 / 93 | 0.2168 | 0.2161 | 0.2205 | -0.0007 [-0.0123, +0.0101] | +0.0036 [-0.0035, +0.0102] | -0.0043 [-0.0161, +0.0073] |
| 4B budget | Political | 25 / 5 / 4 | 0.2234 | 0.1740 | 0.2064 | -0.0494 [-0.1091, +0.0014] | -0.0170 [-0.0364, +0.0000] | -0.0324 [-0.1052, +0.0102] |
| 4B budget | Nonpolitical | 525 / 113 / 89 | 0.2165 | 0.2180 | 0.2211 | +0.0014 [-0.0102, +0.0123] | +0.0045 [-0.0026, +0.0110] | -0.0031 [-0.0150, +0.0093] |
| 4B budget | Equal families | 550 / 118 / 93 | 0.2221 | 0.2201 | 0.2239 | -0.0020 [-0.0153, +0.0107] | +0.0018 [-0.0048, +0.0087] | -0.0038 [-0.0177, +0.0094] |
| 4B nothink | Overall | 550 / 118 / 93 | 0.2168 | 0.2174 | 0.2199 | +0.0005 [-0.0111, +0.0124] | +0.0031 [-0.0044, +0.0102] | -0.0025 [-0.0141, +0.0104] |
| 4B nothink | Political | 25 / 5 / 4 | 0.2234 | 0.1692 | 0.2105 | -0.0542 [-0.1420, +0.0289] | -0.0129 [-0.0381, +0.0268] | -0.0413 [-0.1022, +0.0102] |
| 4B nothink | Nonpolitical | 525 / 113 / 89 | 0.2165 | 0.2195 | 0.2203 | +0.0030 [-0.0082, +0.0143] | +0.0038 [-0.0037, +0.0114] | -0.0008 [-0.0126, +0.0123] |
| 4B nothink | Equal families | 550 / 118 / 93 | 0.2221 | 0.2230 | 0.2240 | +0.0009 [-0.0121, +0.0146] | +0.0018 [-0.0055, +0.0105] | -0.0009 [-0.0148, +0.0133] |
| 9B budget | Overall | 550 / 118 / 93 | 0.2168 | 0.2098 | 0.2177 | -0.0070 [-0.0158, +0.0017] | +0.0009 [-0.0036, +0.0055] | -0.0079 [-0.0161, +0.0002] |
| 9B budget | Political | 25 / 5 / 4 | 0.2234 | 0.1953 | 0.2065 | -0.0280 [-0.0574, +0.0174] | -0.0169 [-0.0363, +0.0016] | -0.0112 [-0.0304, +0.0185] |
| 9B budget | Nonpolitical | 525 / 113 / 89 | 0.2165 | 0.2104 | 0.2182 | -0.0061 [-0.0153, +0.0023] | +0.0017 [-0.0027, +0.0064] | -0.0078 [-0.0164, +0.0002] |
| 9B budget | Equal families | 550 / 118 / 93 | 0.2221 | 0.2144 | 0.2231 | -0.0077 [-0.0182, +0.0023] | +0.0009 [-0.0040, +0.0061] | -0.0086 [-0.0184, +0.0007] |
| 9B nothink | Overall | 550 / 118 / 93 | 0.2168 | 0.2126 | 0.2188 | -0.0042 [-0.0117, +0.0034] | +0.0020 [-0.0009, +0.0050] | -0.0062 [-0.0139, +0.0015] |
| 9B nothink | Political | 25 / 5 / 4 | 0.2234 | 0.2246 | 0.2226 | +0.0012 [-0.0216, +0.0362] | -0.0008 [-0.0028, +0.0019] | +0.0020 [-0.0190, +0.0356] |
| 9B nothink | Nonpolitical | 525 / 113 / 89 | 0.2165 | 0.2121 | 0.2187 | -0.0045 [-0.0122, +0.0031] | +0.0021 [-0.0008, +0.0055] | -0.0066 [-0.0144, +0.0013] |
| 9B nothink | Equal families | 550 / 118 / 93 | 0.2221 | 0.2178 | 0.2247 | -0.0044 [-0.0130, +0.0037] | +0.0026 [-0.0008, +0.0061] | -0.0070 [-0.0156, +0.0011] |

## Final-answer parsing

Each arm has 1,100 samples. A fallback counts one checkpoint-arm with no parsed answer.

| Configuration | With numbers parsed | Without numbers parsed | Crowd fallbacks |
|---|---:|---:|---:|
| 2B budget | 1058 | 1097 | 3 |
| 2B nothink | 1099 | 1100 | 0 |
| 4B budget | 1100 | 1100 | 0 |
| 4B nothink | 1100 | 1100 | 0 |
| 9B budget | 1100 | 1100 | 0 |
| 9B nothink | 1100 | 1100 | 0 |

The pushed forecasts omitted the per-run metadata files. For the canonical scorer, model names and the March 2 revision date came from the corresponding first-run metadata under the same revision-pin protocol. Mode came from the output directory and two samples per arm were verified from every forecast record. These metadata fields do not affect the overall, domain or family-weighted Brier comparisons.
