# Historical evidence reconstruction — first pass

Scope: all 24 shortlisted current-events questions, not all 922 market IDs in the
broad inventory. Work began on 17 November 2026. No forecasting models or paid
inference were used. These are incomplete research packets, not a new benchmark run.

## Temporal rule

For each question, use a conservative cutoff of **00:00 UTC on its ForecastBench
round date**. This is our reconstruction convention, not a claim about the exact
original submission window. Require an archive capture strictly before that time.
Updates made before the cutoff are legitimate information; updates after it are
excluded. An old publication date on today's live page does not establish temporal
eligibility. No live article or search extract is admitted as historical evidence.

Wayback's availability API returns the *nearest* capture, which can be after the
requested time. Every returned timestamp is checked, and a second target thirty
days earlier is tried when the nearest capture is too late. This is not an
exhaustive archive search and can miss a newer valid pre-cutoff capture. Empty
responses and failed requests do not prove that no capture exists.

## Source discovery and verification

1. Preserve the question ID, original wording and forecast cutoff without outcome
   labels in `data/historical_reconstruction/events.json`.
2. Search for news and analyst material for every question. Save queries and source
   URL leads in `discovery.json`. Search date filters proved unreliable: later
   articles were returned and remain quarantined discovery leads.
3. Also use URLs cited in the stored question background as leads. Current question
   background is not itself accepted as an original historical snapshot. Source
   selection has not been blinded to the already-known outcomes; a later validity
   study should preregister or blind retrieval.
4. Query archive metadata, reject late captures, and retrieve a timestamp-specific
   raw replay. Check final redirect host/time and Memento time when provided.
   Keep failed access and excluded-capture records. Request pacing is one second
   globally; the first exploratory scan used four concurrent workers before pacing
   was added and encountered many HTTP 503 responses. A slower retry was recorded.
5. Save hashes of retrieved payload bytes, capture timestamps, source and replay
   URLs, response status and review locators. Gzip payloads must be decompressed for
   reading without changing the recorded raw-payload hash. Do not execute page
   scripts or fetch embedded live assets. Archive error pages, unrelated content,
   navigation, recommendations and advertisements are not evidence.
6. Manually review archived text, then write short factual paraphrases or explicitly
   qualitative analyst views. Distinguish independent forecasts from reprints of
   the same underlying report. Do not manufacture numeric probabilities from prose.

The raw retrieved pages/PDFs and intermediate text stay in ignored `work/` for
review; the repository contains brief derived summaries, hashes and archive links,
rather than copies of complete copyrighted news articles. Model packets contain
only reviewed summaries and their provenance, not raw pages, scripts, live links
for retrieval, search extracts, or outcome labels. An archive link is a citation;
the model must not be given a web tool to follow it.

## Videos and transcripts

A saved video webpage does not demonstrate that video, audio or captions were
saved. The PBS Powell page has been retrieved, but its media bytes have not been
verified. Caption links were extracted from the archived HTML and checked
separately; their archive results are in the source ledger. Do not fetch current
captions or use today's automatically generated transcript as a substitute.

Powell's archived Federal Reserve PDF is a written press-conference transcript,
labelled PRELIMINARY. It is admissible as that archived written source, without a
claim that the corresponding video was captured. An archived Motley Fool article
also contains a written interview transcript, which is identified separately from
unverified video media. No video media has been approved in this pass.

## Current deliverables

- `source_candidates.json`: URL leads for all events; not model evidence.
- `archive_records.json`: capture metadata, exclusions, payload hashes and failures.
- `reviews.json`: reviewed historical summaries, evidence roles, support locators,
  limitations and transcript/media distinctions.
- `model_packets.json`: outcome-free partial notes, **all marked `ready: false`**.
- `coverage.json` and `COVERAGE.md`: per-event counts and remaining gaps.
- `alternative_archive_records.json`: Arquivo.pt checks for events without a
  retrieved Wayback payload. Index hits would still need payload retrieval/review.

`reconstruct_history.py` resumes its checkpoint and regenerates coverage. Use
`--retry-unavailable-per-event 2` for a bounded slower retry of index errors.
`check_alternative_archive.py` checks an alternative archive's version history.
Run `python -m unittest test_reconstruct_history -v` for timestamp and redirect
guards, then `python -m unittest -v` for the existing forecasting tests too.

## Limits and next work

HTTP 503 errors prevent retrieval of many indexed captures. No claim is made that
all 24 events have reconstructed news coverage or expert consensus. Some accepted
notes are old legal or measurement background, not contemporaneous predictions.
Each event needs additional coverage close to its cutoff, independent analyst
views where available, a record of conflicting evidence, and a review for actual
event timing before being marked ready. Sparse expert probability data must remain
explicitly missing rather than being replaced with invented probabilities.

Timestamped capture retrieval plus review provides an auditable temporal boundary,
not an absolute guarantee that a third-party archive has never altered a response.
Hashes fix the bytes retrieved in this session; they do not authenticate the
original publisher's historical server. Retain the capture URL and headers so a
reviewer can independently check it. Do not run or score retrospective forecasts
until the required packets have passed review.
