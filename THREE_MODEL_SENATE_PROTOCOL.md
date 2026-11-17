# Three-model free comparison: Senate control

The user requested at least three other free models. The available small-active candidates cannot form a release-before-forecast comparison on all the NRSC checkpoints. Instead, use the existing ForecastBench Senate-control event at October 25, 2026 00:15 UTC, with archive captures restricted to before midnight. This preserves the historical restriction for one common checkpoint: all three released models existed before this forecast and before the election.

Models: Cohere North Mini Code (about 3B active, June 9 release), NVIDIA Nemotron 3.5 Lightning (about 3B active, August 11 release) and Recursive Flint (about 2.5B active, October 21 release). Lightning reports post-training cutoff May 2026; Flint states knowledge cutoff June 2026. No explicit cutoff was found in the inspected Cohere card; its public release bounds the training of its released checkpoint, not necessarily every currently served alias. OpenRouter serving revisions are unattested for all three. Do not label this certified contamination-free.

The source packet contains the pre-cutoff archived DDHQ July forecast rationale and YouGov October poll shares. The initial estimate sees inputs/reasons but not DDHQ's explicit forecast probability or numerical seat projection, and not the market baseline. Therefore it is not independent of all human analysis. Then reveal H1's Republican-control forecast and C1's exact-target market estimate, preserving event definitions and dates.

C1 is the original ForecastBench-recorded Kalshi price of 0.61 on October 9, sixteen days before the simulated forecast. Do not substitute today's prices or the retrospectively retrieved hourly series. DDHQ's forecast is older and uses market inputs, so sources are not independent. Poll vote shares are not control probabilities. There are too few analyst sources for representative expert consensus.

Run the same short instructions, ten-point search trigger, five-point adjustment cap and evidence-cited update explanation. A bounded query over the already shown poll summary may run; it cannot establish novel documents. Keep raw proposals, structural failures and accepted values separate. Apply the existing conservative rule: retain C1 unless new case-specific evidence supports an adjustment. Never silently repair an invalid output. Fresh conversations isolate models and stages.

After all models finish, load the separate outcome record and report Brier scores and naive blend=(initial AI+C1)/2. No score is available until the dataset confirms a resolved binary outcome. This is one new shared event, not directly comparable with NRSC scores or a general accuracy benchmark. No model is chosen using outcome performance. Health checks precede inference; only explicit free routes with zero price caps and no paid fallbacks may run.

Candidate provenance and health records are in data/acquisition/three_free_candidates.json. Model test code: three_model_senate_test.py. Output: runs/senate-three-models-2026-11-17. Outcomes are never read by the forecasting runner.

## Common flat-format pass before outcome scoring

The detailed pass exhausted the 3,500-token budget without usable JSON for Cohere's update and Lightning's initial forecast. Preserve those attempts and any remaining detailed-pass responses. A common second pass uses fresh initial and update conversations for all three models, the same evidence and system prompt, a flat output schema, an 8,192-token cap, and `reasoning.enabled=false` requested at the API. Providers may not honor the thinking toggle, so report actual usage. This is not a paid fallback or a change of model.

Store the second pass separately in runs/senate-three-models-flat-2026-11-17. The flat schema requests only final probability, evidence IDs, a short update explanation/category and counterargument; the host computes differences, original/crowd values and the naive blend. The five-point cap and ten-point gate are unchanged. No outcome label has been loaded while making this protocol amendment. Treat this as a separately labelled feasibility pass, not evidence that more tokens cause better accuracy.

## Corrected primary pass, before any labels were loaded

The first flat pass exposed two implementation issues. Flint rejects requests that disable reasoning. Also, DDHQ's numeric 57% forecast remained in a limitations sentence even though the main probability and seat projection were withheld. That sentence could contaminate the supposedly numeric-consensus-withheld initial forecast. Preserve both earlier passes as diagnostics, not the primary comparison.

Remove the stray numeric forecast from the initial limitations note, retaining the unmodified final-stage human registry. Add a full-text masking regression test. Run fresh initial and update calls for all three models in runs/senate-three-models-corrected-2026-11-17, with the same corrected packet, 8,192-token budget and short flat tasks. Explicitly name the reason key. Flint must keep reasoning enabled; the other two request it disabled. Record this provider-specific constraint and actual usage instead of claiming identical internal computation. No outcomes have been loaded for selection, retry or packet correction.
