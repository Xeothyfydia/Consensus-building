# Evidence acquisition expansion — 17 November 2026

This is a data collection pass, not a forecasting result. No model inference was run and no API credits were spent. Historical model packets remain incomplete.

## Eight-event workset

The workset covers USMCA extension, US–Houthi ceasefire durability, Powell's early departure, Anthropic's S-1, NRSC v. FEC, Senate reconciliation, Waymo service area, and Democratic Senate control. Selection prioritizes existing source coverage; it is not random and cannot support population-wide accuracy claims. Exact questions, dates and prerequisites are in `data/acquisition/workset.json`.

## Original histories and definitions

- Recovered 168 hourly Kalshi candles for the exact Senate ticker. Every retained bar ends strictly before 25 October 2026 00:00 UTC. The latest reported trade price is $0.64 at 24 October 23:00 UTC. This is a contract price, not an independently calibrated expert probability. These are historical records reported by the API today, not independently preserved pre-cutoff responses.
- Recovered 36 pre-cutoff-created comment candidates on a related Manifold Senate market and one on a related Powell market. Current positions, likes and settlement fields were excluded from the derived dataset. Creation dates do not prove unchanged wording. None is admitted to the strict historical corpus.
- Related Manifold markets have different resolution rules: Senate caucusing/seat rules differ from the Kalshi criterion; the Powell market excludes death whereas the benchmark question may include it. Do not substitute prices or automatically take complements.
- Frozen ForecastBench baseline candidates are preserved separately. They are crowd/market baselines, not a newly reconstructed expert consensus.
- Metaculus returned HTTP 403 on sampled official question/comment endpoints. Remaining questions were not repeatedly probed after the shared restriction. Histories/comments remain missing; no access restriction was bypassed.
- Recovered original question-set versions pinned to Git commits. The May 10 file was committed at 00:07:31 UTC and the October 25 file at 00:05:23 UTC, after our conservative midnight information cutoff. This does not establish earliest publication elsewhere. Before running forecasts, audit actual benchmark issuance and either adopt a documented issuance-based cutoff or explicitly distinguish the definition supplied to the model from pre-cutoff evidence. Do not silently alter cutoff rules after observing scores.

## Specialist and full-publication discovery

Eight targeted searches identify full reports, press-conference transcripts, court materials and analyst publications. Their URLs and discovery records are saved; live search results are discovery leads only. The prior social pass also located the original Steve Roberts podcast and DDHQ forecast release. A podcast's page date does not verify the audio version; unarchived audio and captions remain excluded.

The expanded archive ledger has 56 URLs: 23 reused checks and 33 new checks. Of the new checks, six returned pre-cutoff capture references but unavailable payloads, 17 returned no capture, and ten returned no eligible earlier capture. There are **zero newly retrieved historical payloads in this pass**. A failed lookup does not prove no archive exists. Existing reviewed evidence remains in the historical and social reconstruction directories.

For each future analyst review record, preserve the stated prediction, probability if explicit, publication and capture timestamps, supporting facts, causal explanation, explicit assumptions, counterarguments and revision triggers. Missing items stay missing. Distinguish the author's published reasoning from our interpretation. A poll vote share is not an event probability. Multiple outlets quoting one analyst count as one source; DDHQ's use of market inputs prevents treating it as fully independent of the market baseline.

## Prospective capture

`python collect_prospective.py` creates a new timestamped folder containing raw public Fed monetary-policy RSS and ECB numerical exchange-rate XML, a SHA-256 hash, retrieval times, final URL and relevant response headers. Both initial captures succeeded. These sources are a starting collection workflow, not sufficient coverage of all events. No recurring scheduler is installed.

Run it daily or before each future forecast; expand the source registry with event-specific public primary sources and licensed analyst feeds. Preserve complete analyst wording privately where permitted; commit concise attributed summaries and provenance. Never put newly captured sources in packets for earlier forecast dates. Local timestamps, HTTP dates and hashes do not independently authenticate past publication; an independent archive or trusted timestamp adds stronger evidence.

## Remaining gate before testing

No event has been certified in this pass as meeting the goal of two independent analysts with archived published reasoning. Continue targeted retrieval for the six indexed-but-unavailable payloads and remaining source gaps, audit resolution timing and exact model versions, and finalize the cutoff protocol. Freeze all packets and experimental arms before scoring. A small, coverage-selected pilot can assess feasibility; it cannot establish general accuracy improvements.

Validation: 17 unit tests pass, including strict cutoff, late-fill/edit and comment provenance checks. No paid model or inference request was made.
