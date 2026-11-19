# Focused evidence-completion batch

Working on **2 events**; **137 other research events are shelved**, with their source material preserved. The 100-event expansion goal is deferred while this batch is completed.

| Event | Label verified | Evidence review complete | Approved evidence checkpoints |
|---|---|---|---:|
| Will the U.S. Supreme Court rule in Watson v. Republican National Committee that federal law prohibits states from counting mail-in ballots received after Election Day? | True | True | 5 |
| Will the UK government and the BMA reach a formal agreement to end the resident doctor pay dispute between May 12 and July 1, 2026? | True | False | 0 |

Read [event details, dated sources and analysis](EVENT_DETAILS_DO_NOT_PROMPT.md). Outcomes and retrospective audit information are isolated there and in `outcomes_DO_NOT_PROMPT.json`.

`evidence_ready_checkpoint_inputs.jsonl` contains only source-reviewed forecasting inputs. It is eligible for subsequent model generation, not a finished training set. The initial predictor must receive only the factual subset; expert/public views belong to the separate baseline/correction stages. The full `checkpoint_packets_REVIEW_ONLY.jsonl` also contains blocked checkpoints; do not train on that file.

No model calls were made in this pass. Teacher estimates, corrections and an observed exact-target crowd control remain unavailable. One or two events cannot establish forecast accuracy or support a meaningful train/development/test comparison.

Selection used source availability and question clarity before any new model predictions or scores. This convenient pilot is not a representative benchmark sample.

Rebuild with `python build_lifecycle_dataset.py`, `work/btf3-venv/bin/python audit_lifecycle_labels.py`, then `python audit_lifecycle_release.py`. Release auditing refreshes this folder. Collection defaults to the focused IDs and stops on archive rate limits; `--retry-transient` retries failed requests only after cooldown.
