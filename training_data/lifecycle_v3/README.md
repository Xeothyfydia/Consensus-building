# Lifecycle research inventory — 19 November 2026

The [focused batch](focus_batch/README.md) contains 2 working events; 137 other research events are shelved. The inventory below is retained for audit.

139 active events (86 BTF-3), drawn from 160 raw records. 21 events are excluded: eleven unsuitable/disputed questions, two unverified early settlements with still-future fallback windows, and eight original forecast dates without a defensible pre-resolution window. No remaining provider-reported resolution date is later than the audit date; a provider label alone is not independent verification. A future market closing date does not invalidate an independently completed underlying event.

There are 42 active source-adjudicated labels and 1242 proposed weekly checkpoints. Coverage starts at the first recovered dated forecasting reference or verified platform publication; earlier developments remain background. A benchmark timestamp is not proof of the first-ever question publication. BTF-3 timestamps have unresolved timezone precision, so its first 24 hours are withheld from release. 10 legal/policy onset anchors remain background metadata, not forecasting-period starts. Exact first public resolution times still require review.

## Evidence collection and checkpoint rules

Archive acquisition currently records 1082 requests, including 589 retrieved payloads. The current collection plan contains 40 requests; the review queue contains 363 distinct event/source versions. This is a targeted collection plan, not an exhaustive search of every source. Records include obsolete requests from revised window proposals; these are audit history, not additional evidence. Retrieval never admits a source automatically. 39 lifecycle-specific factual paraphrases and 24 attributed arguments carry byte hashes and exact text locators. These supplement the frozen prior editions. Copyrighted article bodies stay in ignored local caches.

Collection targets early, middle and late periods, with weekly checkpoint candidates and a final pre-boundary checkpoint. Mutable pages are represented only by dated archived bytes. Every prompt-visible source capture must precede its checkpoint. Historical events mentioned in a later article do not make that article available earlier. Chronologies and terminal labels remain in DO_NOT_PROMPT artifacts. A single version of a page does not establish continuous coverage.

Expert/public arguments retain their source attribution. Argument weights prioritize expertise and cap dependent-source groups; they are not probabilities. Crowd/market observations are separately labeled proxies, not expert consensus. Missing analyst forecasts remain missing.

See [the latest readiness pass](TRAINING_READINESS_PASS_2026-11-19.md) for measured changes, and [the next review queue](NEXT_REVIEW_QUEUE_DO_NOT_PROMPT.md) for priorities.

## Readiness

Dataset release ready: **False**. Certified full-duration reviews: 2; research-ready checkpoints: 10; approved training events: 2; approved records: 10. Release requires at least 100 approved events with correlation families kept together in train/development/test partitions. No amount of source presence substitutes for scope, coverage, cutoff-safety and target reviews. See `RELEASE_READINESS.json` and `RELEASE_CRITERIA.md`.

The first-agent baseline may be explicitly AI-synthesized from published reasoning, with expert and public attribution retained. It must never be described as an observed human probability. Direct crowd/market controls require separately verified exact-target dated observations. Seven markets currently lack usable historical settlement rules; recovered current rules remain audit-only until their pre-checkpoint versions are verified.

The generation ledger records 63 model attempts and $0.021372 in reported charges in the current focused run. The durable cap is $5, conservatively including earlier tracked charges/reservations. Model identity and a defensible knowledge bound preceding each checkpoint are required for teacher generation. Initial estimates receive factual notes only; consensus-informed estimates also receive the separately constructed baseline and attributed reasoning. Outcome labels are isolated as supervision targets and never included in model inputs.

## Rebuild

After reviewing new archives, run `python curate_lifecycle_facts.py`, `python curate_lifecycle_onsets.py`, `python curate_lifecycle_labels.py`, `python audit_lifecycle_review_decisions.py`, `python build_lifecycle_dataset.py`, then `work/btf3-venv/bin/python audit_lifecycle_labels.py`, `python audit_lifecycle_release.py`, and `python build_lifecycle_report.py`. Outcome acquisition uses `work/btf3-venv/bin/python acquire_lifecycle_outcome_leads.py` and remains isolated from forecasts. Acquisition: `python collect_lifecycle_archives.py --limit 200`. Reading aids: `work/btf3-venv/bin/python extract_lifecycle_reading_aids.py`. Curated additions: `python curate_lifecycle_facts.py`. Run `python -m unittest test_lifecycle_dataset` and the repository suite before use. Older editions are frozen audit inputs, not the active training export.
