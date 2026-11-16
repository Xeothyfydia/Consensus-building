# Prospective feasibility pilot — fixed before forecasting

## Hypothesis and limits

An AI supplied with collected human forecasts and targeted follow-up evidence may
improve probabilistic forecasts. This run tests execution, not statistical validity.
Four convenience-selected questions from ForecastBench's 2026-11-08 round cover FX,
Sudan diplomacy, SEC rulemaking, and a game release. Forecasts are made on the actual
run date, after the official submission deadline. This is an independent experiment
using ForecastBench questions, not an official submission or leaderboard result.

Do not replay known outcomes and call that a contamination-free test. No outcome
labels enter model prompts. Only confirmed future resolutions can be scored here.
At collection time no supplied source establishes that these four events have
already resolved; verify again before extending this run. Forecasts do not resolve
merely because a deadline passes. Preserve all failures and forecasts.

## Models and arms

AI 1 uses Cohere North Mini Code, a free small-active-parameter model. Both Cohere
and NVIDIA Nemotron Nano act as AI 2 in separate paired trials. Models are about
30B total / 3B active; these are small-active MoE models, not tiny dense models.
Each forecaster sees identical resolution rules and common factual evidence.

1. **Independent**: common evidence, no human report, no question-set background.
2. **Archived crowd**: the question's frozen 2026-10-29 community probability.
3. **Simple average**: mean of independent and archived crowd.
4. **Consensus only**: independent forecast + AI 1 report and analyst sources.
5. **Extra research control**: independent forecast + follow-up evidence, no human
   report, no search plan, no consensus-only response.
6. **Two prong**: initial forecast + consensus-only response + AI 1 report + same
   follow-up evidence. Adjustments may be zero.

Fresh API conversations isolate the arms. Temperature is zero; no fine-tuning.
One sample per model/arm/question. AI 1's report is shared across forecasters.
NVIDIA proposes up to two research queries per question after seeing the report;
the assistant executes at most two searches per question and curates brief sourced
notes. Both models receive the same notes. No search expansion based on outcomes.
This is a human-assisted retrieval prototype, not autonomous web search.

## Human evidence and confounding

The numeric human baseline is a stale prediction-community forecast, not a poll
of experts. EUR/USD has multiple institutional point forecasts, which cannot be
converted into an event probability without a distributional model. Other domains
have sparse analyst views; publisher announcements and official proposals are
facts, not independent expert consensus. AI 1 must disclose these gaps and must
not invent expert probabilities. The experiment therefore does not fully test a
fresh, broad expert-consensus aggregator. Collected source independence is limited.

Common factual packets are manually prepared, using web search/open on the run
date. Analyst evidence is separate. Original question-set background is withheld
because it may quote probabilities. Follow-up sources are collected after the
search plan. Evidence packets record source URLs, publication dates where known,
retrieval dates and access level (page or search extract). Undated pages are
contemporaneous observations, not proofs of historical publication dates.

Research control vs two prong controls for extra evidence, but not all prompt
length, source provenance, or selection effects: search queries themselves were
consensus-informed. A larger study needs an independent equal-budget search arm,
multiple seeds, model role swaps, fresher expert consensus, and automated retrieval.

## Evaluation fixed in advance

Primary contrast: question-level mean Brier(two-prong) minus Brier(consensus-only).
Negative favors targeted research. Key secondary contrast: two-prong minus extra
research control. Compare independent and simple average as additional baselines.
Each question, not each model run, is an independent unit. Average model scores
within question before aggregating. Do not claim significance from four questions.
For a larger study, preregister a random sample of at least 100 distinct events,
cluster related events, use paired cluster bootstrap intervals, and assess
calibration separately. Sample size ultimately depends on variance and effect size.

Use raw paired Brier scores on identical questions. Do not compare these numbers
with ForecastBench's difficulty-adjusted leaderboard. Outcome records require
binary value, source URL and resolution timestamp after forecast completion.
Keep labels separate from model inputs. Unresolved/cancelled questions stay unscored.
Crowd staleness makes it a weak benchmark for a current-information model.

## Cost and reproducibility

Only the two explicit `:free` model IDs are allowed. Check catalog prices before
each stage and impose provider max prices of zero; do not use paid search plugins,
paid fallback models or automatic paid routing. Record model metadata, usage, cost,
exact prompts, timestamps, outputs, request hashes and failures. API keys come only
from an environment variable; never save request authorization headers or keys.
Provider free limits and availability can prevent completion. Three attempts per
call, then stop with an explicit failure. Never replace a failed forecast with 0.5.

Do not upload an API key or `.env`. The target GitHub repository was public at
initial inspection; publication must wait until its private status is verified.
Only code, public-source notes and non-secret model results may be committed.
