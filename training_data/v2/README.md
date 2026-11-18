# Version 2: temporal screening and paired revision episodes

This is a **review candidate dataset**, not an approved fine-tuning export. Older data and model outputs are retained unchanged outside this directory. The active workflows address the first three gaps in `../TRAINING_GAP_REVIEW.md`.

## 1. Temporal validity and model identity

`timing_registry.json` records a conservative exclusion bound or an event-wide quarantine for every cohort event. `timing_boundary_reviews.json` contains six manually checked primary-source timing excerpts and hashes. Post-outcome timing documents are used only for the audit and are never provided to forecasting models.

The screen retains 229 research checkpoint packets and quarantines 76. Four events have event-wide target/date quarantines (Waymo measurement, the AI song criterion/date, Toronto's provider-date conflict and Senate-control market adjudication). Additional checkpoints are excluded at or after conservative signals; two events have no earlier surviving packet. The original 305 packets remain available for provenance and must not be mistaken for the active screened set.

Examples: Texas announced its connection audit on August 3, before the provider's August 10 resolution day. A possible July 14 restriction signal yields an even earlier conservative exclusion pending exact-target review. Toronto's official election day is October 26 versus an October 25 provider day. The Lebanese criterion requires seven days in both specified zones, so an announcement alone is not a confirmed resolution.

Negative events are checked against their original deadline and the earlier provider date. This is **not** an independent proof of the absence of a qualifying event or a certification that no earlier decisive signal existed. Exact target/label adjudication remains a training gate. Quarantine means unsuitable or uncertain, not that every excluded point has proved future leakage.

The 1.5B initial model is an official Qwen GGUF revision dated September 20, 2024. Both its immutable repository revision and downloaded file hash are checked before loading. The stronger editor uses an independently pinned official Qwen 7B revision from the same pre-event period, with all shard hashes verified. Manifests document publisher metadata and limitations: this is stronger identity evidence than a floating hosted alias, not an independent forensic attestation of training history.

Models receive no internet tools; inference scripts block Python socket connections and load local weights. This is not an OS network-namespace attestation. No inference API or paid instance is provisioned. `local_model_manifest.json` records an unused 0.5B setup check; the actual role manifests are `gguf_model_manifest.json` and `editor_model_manifest.json`.

## 2. Complete, attributed training behavior

A complete record includes:

1. An independent initial AI estimate from factual archives, without the crowd anchor, analyst views, outcome labels or timing-audit evidence.
2. The original dated crowd/market proxy, with age and human-only participation limitations; expert consensus remains null when unsupported.
3. Published analyst and public arguments, with attribution and provisional priority weights.
4. A logged local archive search when the initial estimate differs from the anchor by at least ten percentage points. The search can return no additional evidence. It is not a new live-web search or proof that humans overlooked the material.
5. A revised or held forecast, brief cited explanation, and naive average of the initial AI estimate and crowd anchor.

The first unconstrained-decoder pilot produced seven format-complete pairs and three rejected revisions. The bounded-decoder pilot produced ten format-complete pairs. These pilots expose rationale errors; syntax and source-ID checks do not establish truth. All raw responses and rejection reasons remain in immutable run directories.

The bounded decoder couples **hold** with the exact anchor and allows an **adjust** target only on the disclosed small grid: anchor plus or minus 2.5 or 5 percentage points, clamped to the probability range. A change requires a factual citation. No invalid output is silently clipped after generation. Hard decoding constraints enforce the protocol; they do not prove that a small model understood it.

The stronger editor is used for candidate second-stage targets. The initial estimate is a baseline input, **not a gold probability target for training the first model**. Its rationale is not passed to the editor as authoritative evidence. Source fidelity, directional consistency and actual novelty need review before any target can be approved. We do not request or reconstruct private internal thought processes.

`candidate_revision_sft_DO_NOT_TRAIN.jsonl`, when exported, is explicitly marked pending review. `approved_training.jsonl` stays empty until the required gates are approved. No model has been fine-tuned in this work.

## 3. Independent event count and evaluation protection

`revision_episode_packets.jsonl` selects ten distinct events, grouped into nine conservative event families. There is one checkpoint per event, chosen by scanning forward from the earliest available checkpoint until evidence requirements are met. Selection does not choose successful forecasts or count backward from the realized resolution date. Nine selected events are train candidates and one is development-exposed; the three existing validation/test-locked events are excluded from generation.

AI-company IPO questions are kept in one family, and the unrelated Toronto election is distinguished from US midterms while retaining its exposed status. Additional inventory events inherit existing family partitions; remaining family hashes fix provisional reserves before further research. The 898 reserved inventory events are **not new researched or generated training examples**. Their family assignments require review and all generation flags remain disabled. The future reserves contain 661 training candidates, 81 validation candidates, 153 test candidates and three development-exposed events.

This is a larger seed than the original two generated events, not a sufficiently powered training or evaluation sample. Family-balanced candidate weights prevent multiple questions in one family from adding full independent weight. A protected final evaluation still needs source coverage, family review and adequate independent events.

## Reproduce

Use Python 3.12 and a CPU environment with sufficient RAM/disk for the selected quantized weights. The files themselves remain in ignored `work/`; hashes, source URLs and all code are committed.

```sh
python build_timing_registry.py
python prepare_revision_episodes.py
python -m venv work/local-teacher-venv
work/local-teacher-venv/bin/pip install -r requirements-local-teacher.txt
python prepare_local_gguf_teacher.py
work/local-teacher-venv/bin/python generate_revision_episodes.py
python prepare_local_editor.py
work/local-teacher-venv/bin/python generate_editor_revisions.py
work/local-teacher-venv/bin/python repair_editor_proposals.py
python export_revision_candidates.py
python score_revision_seed.py
python score_revision_seed.py --reviewed
python -m unittest discover -q
```

No outcome labels are loaded by the episode selector or model generators. Any later diagnostic scoring must happen in a separate process after predictions are frozen. Do not reuse a changed evidence packet under an old request hash or promote an arbitrary reserve to an untouched test without reviewing family overlap.

## Current results and export gates

See [TOP3_PROGRESS.md](TOP3_PROGRESS.md) for the completed pilot and remaining blockers. The source-feedback repair pass produced ten complete episodes (seven holds, three adjustments). It uses source-fidelity feedback without loading outcomes or scores. Raw responses remain preserved. Two declared editorial text corrections remove an unsupported month and distinguish the crowd anchor from the independent initial estimate; neither changes a probability. These are curator edits, not model self-corrections.

The candidate export contains six hold examples across six events/families. The development-exposed episode and three adjustments with unverified material additional evidence are excluded. All six candidates still require independent temporal, target, consensus and source-fidelity approval. There are zero approved training records and no validated positive adjustment targets. Student inputs omit reviewer feedback, prior proposals and unverified exact-target analyst odds. Feedback can repeat numbers from prior proposals, so the repair run does not claim those numbers were fully withheld.

The raw and source-repaired revisions have event-mean Brier scores of 0.0502565 and 0.044719 respectively, versus 0.0410165 for the dated crowd proxy. These are descriptive diagnostics on ten selected train/development events using unadjudicated provider outcomes, not held-out evidence of improvement. Outcomes are loaded only by the separate scoring script after prediction files are frozen. Current generator settings use a compact 2048-token context and batch size 32; historical run manifests record their actual settings. Code and runtime hashes namespace future runs to preserve prior results.
