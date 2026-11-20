# Next event expansion queue — 2026-11-20

Status: **candidate triage only**. No new event is approved for training by this document.

## Baseline

- Current approved pilot: 2 independent event families / 10 checkpoint records.
- Other 137 events remain shelved; this queue does **not** change the active corpus or unblock generation.
- The existing pilot must remain immutable unless separately reviewed.

## First three candidates to inspect

These three IDs are the only deferred entries whose recorded `harder_gap_reasons` contain **only** `full_duration_coverage_not_certified`. This is a priority heuristic, **not** proof that their labels, evidence or cutoff safety are approved.

1. `btf3:bc22ea66-ffbb-5ada-b4f3-bcb1d807a21a`
2. `btf3:c7840c6b-b160-5789-9ad7-ec52fddb8840`
3. `btf3:9342a658-b8b5-5030-8f7b-9112c25ea8bd`

Source: `training_data/lifecycle_v3/FOCUS_BATCH_DO_NOT_PROMPT.json` (deferred-event gap metadata). Verify current gap state against release audits before acting.

## Per-event review sequence

1. Read the original question and settlement criteria; check independent label evidence, proof bytes, and resolution time.
2. Reconstruct the forecasting period from dated original records; reject checkpoints that are at/after the conservative resolution bound.
3. Check archived source bytes/capture timestamps at each proposed checkpoint, including expert and stakeholder arguments, source dependence and missing developments.
4. Perform and bind explicit scope, narrative coverage, source, cutoff-safety and target reviews; require at least 3 substantively reviewed checkpoints with the minimum evidence in `RELEASE_CRITERIA.md`.
5. Only after the audits pass, consider adding the event to the focused batch and running authorized teacher generation. Keep outcomes outside model inputs and all related checkpoints in one event-family split.
6. Regenerate release reports and run tests. Do not change status flags or approve records just to increase counts.

## Guardrails

- Do not treat AI-synthesized consensus as an observed crowd probability.
- No paid model calls in this triage step. Existing Qwen $5 total cap remains.
- Do not automatically unshelve all 137 events.
- Preserve raw source bodies and credentials in ignored local storage; never commit them.
- Any model-generated correction must be evidence-supported, not selected to match the outcome.

## Immediate next action

Open the existing evidence, label and coverage audits for the first three IDs, identify their exact event questions and checkpoint gaps, and select **one** for full review before expanding further.
