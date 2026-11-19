# Active lifecycle corpus — 19 November 2026

147 active events (94 BTF-3), drawn from 160 raw records. Thirteen events are excluded from this edition: eleven unsuitable/disputed questions and two unverified early settlements with still-future fallback windows. No remaining provider-reported resolution date is later than the audit date; a provider label alone is not independent verification. A future market closing date does not invalidate an independently completed underlying event.

There are 41 source-adjudicated label records and 2358 proposed weekly checkpoints. 10 operational episode starts have source anchors. Two events lack a supported pre-resolution starting window and therefore have no checkpoints. Other starts remain proposals requiring review. Exact first public resolution hours and timezone handling still require review.

## Evidence collection and checkpoint rules

Archive acquisition currently records 567 requests, including 370 retrieved payloads. The current collection plan contains 467 requests; the review queue contains 223 distinct event/source versions. This is a targeted collection plan, not an exhaustive search of every source. Records include obsolete requests from revised window proposals; these are audit history, not additional evidence. Retrieval never admits a source automatically. 23 lifecycle-specific factual paraphrases and 9 attributed arguments carry byte hashes and exact text locators. These supplement the frozen prior editions. Copyrighted article bodies stay in ignored local caches.

Collection targets early, middle and late periods, with weekly checkpoint candidates and a final pre-boundary checkpoint. Mutable pages are represented only by dated archived bytes. Every prompt-visible source capture must precede its checkpoint. Historical events mentioned in a later article do not make that article available earlier. Chronologies and terminal labels remain in DO_NOT_PROMPT artifacts. A single version of a page does not establish continuous coverage.

Expert/public arguments retain their source attribution. Argument weights prioritize expertise and cap dependent-source groups; they are not probabilities. Crowd/market observations are separately labeled proxies, not expert consensus. Missing analyst forecasts remain missing.

See [the latest verification pass](VERIFICATION_PASS_2026-11-19.md) for measured changes, and [the next review queue](NEXT_REVIEW_QUEUE_DO_NOT_PROMPT.md) for priorities.

## Readiness

**Not ready for training.** Zero events have certified full-duration coverage and the approved export is empty. Inspect `coverage_gaps_DO_NOT_PROMPT.json` for per-event early/middle/late gaps and `EVENT_HISTORIES_DO_NOT_PROMPT.md` for partial chronologies. Missing onset evidence, first-resolution timing, independent labels, opinions, and teacher targets remain explicit blockers. Gathering every possible source is not a verifiable completeness standard; each event needs a substantive coverage review.

No model calls were made; inference spending remains $0. Checkpoints before a model's verified training cutoff cannot support a leakage-controlled retrospective test. All checkpoints remain research-only.

## Rebuild

After reviewing new archives, run `python curate_lifecycle_facts.py`, `python curate_lifecycle_onsets.py`, `python curate_lifecycle_labels.py`, `python audit_lifecycle_review_decisions.py`, `python build_lifecycle_dataset.py`, then `python build_lifecycle_report.py`. Outcome acquisition uses `work/btf3-venv/bin/python acquire_lifecycle_outcome_leads.py` and remains isolated from forecasts. Acquisition: `python collect_lifecycle_archives.py --limit 200`. Reading aids: `work/btf3-venv/bin/python extract_lifecycle_reading_aids.py`. Curated additions: `python curate_lifecycle_facts.py`. Run `python -m unittest test_lifecycle_dataset` and the repository suite before use. Older editions are frozen audit inputs, not the active training export.
