# Unscored event research

**Batch 5 is the independent candidate.** The UK unemployment threshold uses six qualifying contracts in the cached Kalshi parent. The upper middle quote of the selected 5.2% contract was 0.58. No matching target or parent was found in the three simple verification splits, full or pilot checkpoints, or the original 17-parent extension. This checks target independence only. Related macroeconomic indicators can be correlated across events.

The four checkpoints have 5, 7, 10 and 11 cumulative facts drawn from seven distinct ONS and Bank of England releases. ONS reports overlapping three-month labour estimates. The business surveys give indirect context, including the April 2 release about March employment, which postdates the reference period. The Bank's February and March releases give different vintages of January employment growth. Each is kept as reported. An initial 5.2% unemployment reading for October–December is a lagged indicator, not a February observation.

**Batch 4 is for shared-series sensitivity only.** The UK event is preferred because the US mortgage annual threshold and simple train questions on November 19 and 25 share the Freddie Mac series. These are distinct market parents and dates. The Freddie Mac issuer release index captures each publication date and rate. Its pagination drifts. Files p2.gz through p6.gz preserve the HTML used for release hashes. The individual links are for navigation, some returned HTTP 503. All 21 values also match https://www.freddiemac.com/pmms/archive (archive.gz).

## Replay

Run `python -B build_uk.py` and `python -B build.py` in this directory to rebuild the JSONL from the 13 qualifying contract snapshots and compressed issuer releases. Source hashes are over uncompressed bytes. Release availability uses midnight UTC after the release date. Each included release precedes the quote strictly and the checkpoint by at least 24 hours. Never pass complete archives, market metadata or price histories to a model. Only the checkpoint input is intended as prompt text.

The optional `python -B screen_new.py` replays the parent screen with the workspace's /workspace/work/events-research metadata and helpers. The candles directory contains daily YES quotes, acquisition URLs and hashes of canonical JSON responses. The parent universe is limited to captured listings with at least 42 days and positive volume. This was a targeted search for non-climate events with accessible contemporaneous releases, not an exchange census. The original selection rule applies within each parent.

Brazil and Russia meeting candidates overlapped existing policy targets. South African GDP had eligible quotes but the statistical release URLs checked returned challenge pages or no usable PDFs. Other exploratory series including diesel, Spanish GDP and non-UK unemployment were not fully vetted. No settlement or scoring work is included.
