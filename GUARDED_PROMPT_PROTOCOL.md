# Guarded prompt revision

This is a post-hoc prompt-quality exercise on the same NRSC event after viewing its first result. It is not a new held-out accuracy evaluation. Preserve the old experiment and use `runs/nrsc-guarded-v2-2026-11-17`. Only the verified free NVIDIA route is allowed.

Human inputs have host-owned H IDs, the frozen crowd baseline has C1, and the AI estimate has M1. AI 1 never sees M1. The model cannot author or modify the human numerical registry. A broader-event forecast stays broader; qualitative views never acquire invented numerical odds. No representative expert consensus was collected here: C1 is the stale exact-event crowd forecast, while H1 and H2 supply analyst reasoning. The final output must retain this distinction.

A discrepancy below **10 percentage points** keeps C1 unchanged. A larger discrepancy triggers up to two queries against reviewed pre-cutoff archived summaries. This is an operational threshold, not a statistical significance test. Search both supporting and opposing explanations. Information can be absent from our packet without being overlooked by all analysts. No result, redundant evidence or missing required facts can justify no adjustment.

A nonzero proposal requires retrieved archive IDs, a claim of material new information and an explicit counterargument. The maximum adjustment is **five percentage points** either way. This cap implements the user's small-adjustment preference; it is not an empirically optimized calibration rule. It may constrain improvements and should be evaluated separately in a larger study. The host computes the final probability, validates bounds and rejects unknown sources. No clipping or silent replacement of rejected proposals is allowed.

The system prompt is in `guarded_consensus.py`. The new runner is `guarded_diagnostic.py`. The host validates structural provenance and arithmetic, not the truth of arbitrary prose or the strength of causal evidence. Narrative fields prohibit numeric estimates to reduce attribution errors, but semantic review remains required. Instructions and IDs cannot guarantee absence of all hallucinations or historical weight contamination.

The archive search is a transparent, bounded keyword retriever over the already reviewed summaries, not autonomous browsing of all Wayback pages. Unanswered research needs must remain missing. Researcher review of the proposed adjustment occurs before accepting it as a forecast. No outcome labels enter this runner and no same-event score is used to validate prompt improvement.

## Format correction before retry

The first guarded attempt returned a value outside the required zero-to-one
probability interval and failed validation on all three attempts. The replacement
system prompt had omitted the original explicit fraction convention. Preserve
that failed run, restore the fraction convention explicitly in system and task
instructions, and rerun in `runs/nrsc-guarded-v2-retry-2026-11-17`. Do not silently
convert rejected percentage-like values into probabilities. No accepted forecast
was produced by the first guarded attempt. The retry remains post-hoc.

## Review and validation record

The retry produced a two-point downward proposal. The initial narrative validator
mistook a digit in a registered source ID for an estimate. It now removes known
retrieved source IDs before checking; a regression test covers this case. The
proposal then passed structural validation but failed explicit semantic review:
the retrieved general legal background did not answer the research needs or
establish a new case-specific reason for changing C1. The review retained C1 and
records the proposed and accepted values separately. No raw model output changed.
The retriever additionally rejects missing or malformed capture timestamps.
