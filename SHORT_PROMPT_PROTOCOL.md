# Short-guideline rerun

The user requested a shorter prompt. Use the same free NVIDIA model, event,
archived facts, human registry, crowd anchor, ten-point retrieval trigger,
five-point cap and retrieval pool as the guarded run. Preserve all prior runs.
Only system/task wording is shortened, with the prior illustrative probability
removed. The query task explicitly retains the historical evidence cutoff.

The compact system prompt is in short_forecast_prompt.py. Run with
short_guidelines_diagnostic.py into runs/nrsc-short-v3-2026-11-17.
Source ownership, cutoff filtering, probability validation and adjustment limits
remain host checks. Raw model proposals and semantically accepted/rejected final
values must remain distinct. Human semantic review is still part of the workflow.
Report all descriptive Brier scores and naive blend=(independent+C1)/2 after
forecast completion. This is another post-hoc same-event diagnostic, not a test
that shorter instructions cause better accuracy. Both wording and stochastic
sampling effects may change results. No new outcome-blind claim is made.
