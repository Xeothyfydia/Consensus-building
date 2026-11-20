# Focused training-data pilot

Working on **2 events**; **137 other research events are shelved**, with their source material preserved. The 100-event expansion goal is deferred while this batch is completed.

| Event | Label verified | Evidence review complete | Approved evidence checkpoints |
|---|---|---|---:|
| Will the U.S. Supreme Court rule in Watson v. Republican National Committee that federal law prohibits states from counting mail-in ballots received after Election Day? | True | True | 5 |
| Will the UK government and the BMA reach a formal agreement to end the resident doctor pay dispute between May 12 and July 1, 2026? | True | True | 5 |

Read [event details, dated sources and analysis](EVENT_DETAILS_DO_NOT_PROMPT.md). Outcomes and retrospective audit information are isolated there and in `outcomes_DO_NOT_PROMPT.json`.

Training-ready pilot events: **2**; approved records: **10**. Use `approved_training_export.jsonl`, not the full research checkpoint file. Evidence-only inputs remain in `evidence_ready_checkpoint_inputs.jsonl`.

Each approved record separates `initial_input`, `baseline_input`, and `correction_input`. The blinded initial input excludes opinions, article URLs and curator comments that could reveal analyst stance or later developments. `target_outcome` is the verified binary supervision label and never appears inside a model input. Train probability calibration against that label; initial/baseline probabilities are diagnostic model outputs, not probability ground truth.

Raw Qwen proposals and generation traces are retained. Edited explanations are explicitly AI-curator evidence summaries, not original/private model reasoning. `correction_input` preserves the actual raw model proposals used in generation; curated targets can therefore teach source-attribution repairs. One unsupported raw adjustment was rejected under the baseline-retention guard. The curated correction demonstrations all retain the baseline: this pilot supports source citation, integration and abstention tests, but has no approved residual-adjustment examples for a balanced adjustment curriculum.

The durable ledger records 63 API attempts, $0.021372 in reported generation charges, and $0.038754 charged/reserved including the earlier tracked experiment, against the $5 cap. Qwen3.5-9B is pinned to the named public model and provider policy; routed weight bytes are not independently attested. Its pre-checkpoint knowledge bound is conditional on that identity mapping.

No approved exact-target observed crowd-probability control is available. The baseline is explicitly an AI synthesis of published qualitative views. Two events cannot establish forecast accuracy or support a meaningful train/development/test comparison; the 100-event benchmark release remains unapproved.

Preserved family assignments: 5 train and 5 development records, each split containing one event family; no test family. These assignments are for the eventual expanded corpus, not evidence that two events suffice to train or evaluate a useful forecasting model.

Selection used source availability and question clarity before any new model predictions or scores. This convenient pilot is not a representative benchmark sample.

Rebuild with `python build_lifecycle_dataset.py`, `work/btf3-venv/bin/python audit_lifecycle_labels.py`, then `python audit_lifecycle_release.py`. Release auditing refreshes this folder. Collection defaults to the focused IDs and stops on archive rate limits; `--retry-transient` retries failed requests only after cooldown.
