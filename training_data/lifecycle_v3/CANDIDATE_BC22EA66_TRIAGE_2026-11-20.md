# Candidate bc22ea66 — initial evidence triage (2026-11-20)

**Status: NOT TRAINING READY.** No changes to the active dataset, labels, checkpoint approvals or spending.

Event key: `btf3:bc22ea66-ffbb-5ada-b4f3-bcb1d807a21a`.

## Repository evidence inspected

- `training_data/lifecycle_v3/FOCUS_BATCH_DO_NOT_PROMPT.json`: event is shelved; its recorded harder-gap list contains only `full_duration_coverage_not_certified`. This is a coarse historical queue flag, not a release audit.
- `training_data/lifecycle_v3/reviewed_opinion_specs.json`: reviewed May 8, 2026 archive capture of a farm-bill analysis attributed to Sara Wyant (source ID `lifecycle-argument-bc22ea66-2`; capture `20260508121533`; SHA256 `b32e094b4d4e1d18796fca6e103197930b144a6e5c8f9db4f8d53cd08e46a92c`). The captured analysis describes Senate bipartisan bargaining challenges following House passage, including a 60-vote hurdle and disagreements over SNAP, pesticide rules and state animal-welfare laws. It states **no numerical passage probability or completion date**.
- `training_data/lifecycle_v3/readiness_reviews_DO_NOT_PROMPT.json` has no review entry for this ID.
- `training_data/lifecycle_v3/focused_label_adjudications_DO_NOT_PROMPT.json` has no focused label adjudication for this ID.
- `training_data/lifecycle_v3/reviewed_fact_specs.json` has no reviewed fact entry for this ID in the inspected file.

## Unverified items / blockers

1. Retrieve the **exact original event question**, settlement criteria, forecast opening/reference, resolution timestamp and independently supported outcome. Do not infer the question or label from the farm-bill article.
2. Locate original raw candidate checkpoint packets and label audit records, including any source material in ignored local storage. GitHub's `training_data/btf3/checkpoint_packets_REVIEW_ONLY.jsonl` returned empty content during this review, so no checkpoint-level review was possible here.
3. Reconstruct all material developments between the earliest defensible forecast reference and the conservative cutoff; distinguish background from in-window evidence.
4. Inspect archived bytes, Memento capture times, factual evidence, competing expert/stakeholder arguments and source independence **at each checkpoint**. Do not assume that the May 8 capture was available before May 8.
5. Explicitly approve scope, full-duration narrative, cutoff safety and >=3 evidence-complete checkpoints, binding reviews to exact content hashes. Keep outcomes and retrospective audits out of model inputs.
6. Only after evidence approval, use the already-authorized teacher model within the existing $5 total cap, review generated targets, and rerun release audits and tests.

## Decision

**Hold.** Existing source evidence makes this a worthwhile candidate to investigate, but the retrieved files do not establish its exact target, settlement, full-period coverage or three approved checkpoints. No new training-ready event can be claimed from this review.

Next: locate the event in the broader raw lifecycle corpus and label adjudication artifacts; obtain raw archive payloads for actual source-content verification. Do not promote it solely because the queue lists one gap.
