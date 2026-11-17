# ForecastBench training-data staging

**Free models only. This is a provisional research dataset, not an approved fine-tuning set.**

The inventory covers 922 resolved benchmark questions. A coverage-first seed cohort contains 24 current-event questions and 305 checkpoint packets. These are not 305 independent events or a representative benchmark sample. The checkpoint schedule starts from recovered question publication: daily during the first week, then weekly, plus original benchmark rounds. It is not scheduled backwards from the realized outcome.

The latest source expansion is documented in [PERSPECTIVE_EXPANSION.md](PERSPECTIVE_EXPANSION.md), with current counts in `perspective_expansion_summary.json`. Readable narratives are in `event_narratives/`; all checkpoint versions are in `checkpoint_narratives.jsonl`. Earlier teacher forecasts retain their original evidence version and have not been rerun.

## Temporal evidence and consensus

`original_rounds.json` records original question-file commits and content hashes. `reviewed_sources.jsonl` contains bounded paraphrases of archived sources, their archive timestamps, payload hashes, limitations and supporting text locations. Only captures strictly earlier than each checkpoint enter `checkpoints.jsonl`; the latest eligible version of each URL is selected. Discovery results, unreviewed captures, empty app shells, error pages and later captures do not enter model prompts. Full article payloads and extracted review text remain under ignored `work/`.

`human_consensus.crowd_proxy` is the original benchmark's dated crowd/market observation. Its age is explicit; human-only participation is unverified. It is not a newly reconstructed daily consensus. Independent analyst views are separate. Qualitative commentary and poll vote shares are never converted into event probabilities. Exact-target expert consensus remains null unless independently reviewed evidence supports an aggregation. Published analyst arguments are not asserted to be the cause of a market price.

## Teacher generation

`generate_training_teachers.py` uses the zero-price NVIDIA NanoOmni route, checks its current catalog price, sets provider maximum prices to zero, and disables paid fallbacks. Initial estimates receive only factual-context sources; they do not receive analyst forecasts, the crowd anchor or outcome labels. A separate call summarizes supplied published analyst reasons without inventing numerical odds. Each output needs brief source-cited evidence and an explanation of its relevance. Missing reasons, invalid probabilities, invented source IDs or generated consensus probabilities trigger a repair prompt. Every API attempt and usage report is retained in `teacher_calls/` without credentials. Cached successful requests are reused only if the request hash matches.

These are model-reported explanations, not access to private internal thought processes. Format-valid citations do not establish factual fidelity. A spot check found an unsupported blanket statement about evidence age, so all generated explanations remain pending semantic review. Older release dates and reported training cutoffs do not attest the precise hosted model weights or prove absence of memorization.

## Files and exclusions

- `event_inventory.jsonl`: all event metadata; not all events have been researched.
- `cohort.jsonl`, `coverage.json`, `manifest.json`: selected cohort, gaps and counts.
- `checkpoints.jsonl`: timestamped evidence and consensus packets.
- `outcome_labels_DO_NOT_PROMPT.jsonl`: outcome labels kept outside generation inputs.
- `split_manifest.json`: provisional family-level splits; related checkpoints stay together. Previously explored NRSC and Senate-control families are marked development-exposed.
- `archive_acquisition.json`, `late_archive_acquisition.json`: 214 archive checks, including failures; absence of a returned capture is not proof that no capture exists.
- `source_review_queue.json`: captures awaiting review or explicitly excluded.
- `provisional_teacher_records.jsonl`: generated examples, all blocked from training pending review.
- `teacher_generation_summary.json`: completed generation counts and statuses.
- `free_model_policy.json`: explicit free-only policy and observed catalog entry.

A row is not training-ready until actual public event timing, source sufficiency, source independence, event-family splits and explanation fidelity are checked. The provider's resolution date may lag the time the answer became public; comparison against that date alone is insufficient. Locked evaluation examples must never be included in a training export. No training job or approved SFT export has been launched.

## Reproduce

Run these from the repository root. Supply `OPENROUTER_API_KEY` through the environment; do not put it in a file committed to Git.

```sh
python build_training_inventory.py
python prepare_training_checkpoints.py
python build_checkpoint_narratives.py
python -m unittest discover -q
python generate_training_teachers.py
```

Archive acquisition and review are separate steps; `extract_training_review_text.py` never automatically approves extracted text. `acquire_training_archives.py --late` searches later historical windows, but eligibility is still checked separately for every checkpoint. The finite searches do not establish exhaustive coverage of all sources or platforms.
