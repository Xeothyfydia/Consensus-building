# BTF-3 politics and current-affairs research corpus

Source: [FutureSearch BTF-3](https://huggingface.co/datasets/futuresearch-ai/BTF-3), immutable revision `dab8b6c08757dbfcd72a94e85908bd726e8f1a40`. Dataset-derived material is attributed to FutureSearch and subject to **CC-BY-NC-4.0**. This research export is for noncommercial use. Original linked articles retain their own rights; raw archived bodies are local, ignored research caches, not redistributed here.

## What was added

100 binary politics/current-affairs questions, with provider event overviews and resolution criteria. No sports or weather. The selected forecast dates are May 16 (46 questions) and May 29, 2026 (54). These are 100 distinct target families but only 82 broader correlation clusters; they must not be treated as 100 independent observations. The combined inventory has 160 IDs; cross-dataset semantic deduplication is still pending.

`EVENT_INDEX.md` lists every selected question. `weighted_opinion_packets_REVIEW_ONLY.jsonl` is the current research packet export. All records remain blocked from approved training and model experiments pending the gates below.

The source URL index supplies discovery metadata, not article text or expert endorsements. There are 967 unverified leads. Archive acquisition retrieved 299 captures across all 100 events. Retrieval does not establish relevance, expertise, or a usable opinion. This does not mean that every event has a relevant, substantive reviewed source.

37 reviewed opinion records cover 19 events with expert arguments and ten with public/stakeholder arguments. Some categories overlap. The public category includes corporate and union/government stakeholders and pseudonymous/anonymous reader comments; it is not representative public polling. Summaries preserve reasons, opposing arguments and limits. Curatorial review and weighting were AI-assisted, not independently human-certified. Most events still require substantive opinion review and broader perspectives.

## Leakage and target safeguards

- The packet cutoff is the exact provider `present_date`, not the later end-of-day retrieval boundary. Naive provider timestamps are provisionally interpreted as UTC and require independent audit.
- Retrieved captures must precede that cutoff, which is stricter than preceding resolution. Bytes are SHA-256 bound to the source review. Capture dates, exact URLs and evidence locators are retained.
- Provider backgrounds are used as requested, but are marked provider-claimed historical overviews, not independently audited reconstructions.
- Outcomes are isolated in `outcomes_DO_NOT_PROMPT.jsonl`. Provider resolution explanations are machine-generated with partial human spot-checking: independent label adjudication remains necessary.
- BTF-3 `sota_forecast_probability` and rationale are AI outputs. They are excluded from the input export and cannot serve as human consensus.
- Opinion weights prioritize arguments: verified relevant expert 3, specialist/attributed expert reporting 2, interested stakeholder 1, identified general public 0.5, anonymous public 0.25. Specificity and evidential support discount these weights; dependent-source groups are capped at 3. These are subjective research judgments, not calibrated probability weights.
- No numerical forecast is invented from qualitative prose, poll shares or comment popularity. Currently **zero selected events have verified numerical human consensus**.
- These questions are training candidates. Future scoring on this selected/reviewed collection is descriptive, not untouched test performance. Split by correlated event families and freeze an independent evaluation set before optimizing prompts or blend weights.

## Qwen experiment

The user authorized `qwen/qwen3.5-9b` for independent forecasts and subsequent consensus-informed revisions, with a **$5 total cap**. No inference requests have been sent and spending remains **$0**. This is a recorded policy, not a running budget-enforcement service.

The anchored numerical-consensus experiment is not ready: exact-target dated human probabilities are missing, and temporal/label review remains pending. Model release before a forecast date does not itself prove a training cutoff or eliminate model contamination. Do not claim a clean historical benchmark until the exact model version and cutoff limitations are documented.

When ready: generate the initial probability without human opinions; then reveal the dated human consensus and its supporting/contrary arguments. Request a brief source-cited justification for keeping or modestly adjusting the consensus, checking unsupported assumptions only when evidence supports the objection. Require a concise explanation when missing; do not request private chain-of-thought. Reserve projected request cost before each call and retry; include all stages and retries within $5. Report initial AI, crowd, adjusted forecast and naive blend Brier scores. Fit any blend coefficient only on development event families.

## Reproduction

From the repository root:

```sh
python download_btf3.py
python -m venv work/btf3-venv
work/btf3-venv/bin/pip install -r requirements-btf3.txt
work/btf3-venv/bin/python build_btf3_corpus.py
python acquire_btf3_opinions.py
python acquire_btf3_overview_sources.py
work/btf3-venv/bin/python extract_btf3_reading_aids.py
python curate_btf3_initial_opinions.py
python curate_btf3_additional_opinions.py
python assemble_btf3_opinions.py
python -m unittest discover -q
```

Archive services can change or fail; new retrievals are not guaranteed byte-identical. Preserve the committed capture registry and reviewed hashes; never silently substitute a live page or accept a new body under an old review. Known unavailable URLs are skipped during acquisition. A missing returned capture does not prove the page did not exist.

## Latest readiness audit

See [TRAINING_READINESS_REVIEW.md](TRAINING_READINESS_REVIEW.md) for ranked gaps and the decision **not to train yet**. Eight original reference checkpoints are now excluded for timing, with five supported by archived decisive records and additional conservative exclusions from dated records; a ninth is excluded for an ambiguous case number. `checkpoint_packets_REVIEW_ONLY.jsonl` contains 300 candidate reconstructions at the original reference and seven/14 days earlier. Later provider overviews are withheld from every checkpoint pending claim review. Earlier question/premise availability is not yet certified. Nine source versions are excluded for inadequate text, conflicting dates or a wrong-year proceeding.

After acquiring additional evidence, run:

```sh
python acquire_btf3_audit_sources.py
python acquire_btf3_supplemental.py
work/btf3-venv/bin/python extract_btf3_reading_aids.py
python curate_btf3_audit_evidence.py
python curate_btf3_followup_opinions.py
python assemble_btf3_opinions.py
python build_btf3_checkpoint_audit.py
work/btf3-venv/bin/python audit_btf3_readiness.py
```

`check_btf3_outcomes_separately.py` reads labels and writes only a separate DO_NOT_PROMPT corroboration file. Never use that output in source discovery, model prompts or teacher explanations. Audit and exclusion registries are not forecasting evidence.

## Current repair status

[ISSUE_RESOLUTION_PROGRESS.md](ISSUE_RESOLUTION_PROGRESS.md) supersedes the earlier review's coverage counts and provisional Pitchford flag. Ten labels have source-based adjudications. The active nonquarantined research export has 285 checkpoints; it remains unapproved for training. The recovered Bank of Israel 53% price is a May 3 near-target market proxy, never expert consensus. `DATA_READINESS_PROFILES.json` distinguishes qualitative consensus synthesis from numerical human-baseline evaluation.

To reproduce the additional review outputs (local caches/archives required):

```sh
python collect_btf3_primary_outcomes.py
python adjudicate_btf3_court_labels.py
python adjudicate_btf3_other_labels.py
work/btf3-venv/bin/python extract_btf3_reading_aids.py
python recover_btf3_crowd_proxy.py
python curate_btf3_verified_context.py
python resolve_btf3_timing_exclusions.py
python assemble_btf3_opinions.py
python build_btf3_checkpoint_audit.py
work/btf3-venv/bin/python audit_btf3_readiness.py
```

The first three commands inspect post-event outcome documents; their outputs must never be used as forecast evidence.
