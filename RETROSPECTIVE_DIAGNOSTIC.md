# NRSC exploratory retrospective diagnostic

Fixed before model calls, 17 November 2026. This one-event, one-forecaster run tests execution and evidence use. It is not a statistical test of accuracy or a certified contamination-free benchmark.

## Selection and timing

The seven other workset events remain incomplete. NRSC was selected because the targeted search recovered two archived directional analyst assessments, including one explicit probability, plus separate legal context. Selection was based on coverage; the researcher already knows outcomes and source discovery was not blinded.

Simulated forecast time: 10 May 2026 00:15 UTC. Evidence cutoff remains 00:00 UTC. The question definition comes from the original ForecastBench commit at 00:07:31 UTC, before the simulated forecast. This explicitly revises the earlier midnight forecast assumption before running any retrospective forecasts. It does not make this an official ForecastBench submission. Evidence is deliberately slightly stale.

The analyst reports are not a representative expert consensus. Hans von Spakovsky's 60% forecast concerns NRSC prevailing, which is broader than the exact benchmark criterion. Perkins Coie supplies a qualitative view and counterarguments, not numerical odds. Do not average a qualitative view as though it supplied a numerical estimate. The April 30 frozen Metaculus crowd baseline is 0.72, from the original question file, and remains distinct from the analyst assessments.

## Model and arms

Only `google/gemma-4-26b-a4b-it:free`, 3.8B active parameters, is allowed. Check catalog prices and save metadata before inference; set maximum provider prices to zero, no paid fallback and no tools/web plugins. The same model serves both AI roles in fresh conversations. This tests a two-role workflow, not independent model families. Google documents January 2025 pretraining cutoff and an April 2026 release, but OpenRouter does not provide an immutable historical checkpoint attestation here. Later post-training or endpoint changes cannot be excluded.

1. AI 1 summarizes the two archived analyst assessments, preserving probability definitions and gaps.
2. AI 2 forecasts independently from exact rules and common factual context.
3. Consensus-only forecast receives the independent forecast and AI 1 report.
4. AI 2 proposes up to two areas of missing evidence. The researcher records whether the separately archived CRS legal overview addresses these areas. A fixed precollected CRS overview is the only follow-up evidence available for this diagnostic; no unverified live material is admitted.
5. Extra-evidence control receives the independent forecast and the same CRS follow-up, without analyst report or consensus forecast.
6. Two-prong forecast receives independent and consensus forecasts, AI 1 report and CRS follow-up.
7. Simple average is the mean of independent forecast and frozen 0.72 crowd baseline.

This fixed follow-up pool cannot demonstrate autonomous discovery of evidence humans missed. The plan can indicate needs the pool does not satisfy. Evidence amount, prompt length and human source selection are incompletely controlled. Each request has at most three attempts; preserve failures. Temperature zero, one sample per arm, no fine-tuning. No outcome labels, later comments, current resolution fields or live search snippets enter prompts. Short sourced paraphrases come from reviewed pre-cutoff archived payloads.

## Scoring

Only after model forecasts finish, load the separately stored binary resolution. Report each arm's Brier score and paired differences; descriptive only, no significance or calibration claims from one event. Missing calls stay missing; do not replace them with 0.5. If the model is unavailable, preserve the failure and stop. Do not switch to a newer or paid model.

## Authorized model substitution before the NVIDIA run

On 17 November 2026, after three failed Gemma requests and before any successful
diagnostic response, substitute `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`
for both roles. The user authorized running the test with the verified alternative.
NVIDIA reports data collection during 2019–2025 and release on April 28, 2026;
these statements occur in a pre-forecast model-card revision. Exact hosted weights
remain unattested. See ALTERNATIVE_MODEL.md. The model has about 3B active
parameters; total weights are approximately 31B. Use a fresh run directory,
`runs/nrsc-nemotron-diagnostic-2026-11-17`, preserve the Gemma failures, and keep
evidence, prompts, arms, retry policy and scoring unchanged. No outcome label is
loaded by the forecasting runner.
