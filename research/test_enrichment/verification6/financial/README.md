# Independent financial source verification

All 45 lines matched. The audit used 19 distinct filing documents for 21 company readings, 21 Binance daily archives, one SEC company concept covering three share counts, and seven issuer submissions indexes. No discrepancies appeared in the values or dated evidence.

## Reproduction

Run `python3 replay.py "$(mktemp -d)" > /tmp/financial6/replayed.jsonl` from this directory after creating /tmp/financial6. Use Linux, Python 3.11 or later with assertions enabled, curl, English month names and network access. Pass a previously populated cache directory to repeat offline. The program uses SHA-256 of each URL as its cache key, retains response headers alongside the body, and exits nonzero if any line fails. Live SEC indexes change over time and older filings can leave the recent list. The script compares content and records response hashes.

The inputs were as follows.

| Input relative to test_enrichment | SHA-256 |
|---|---|
| company/facts.jsonl | 14589ff6a680cba22fd6cb57f37a382efa3f97ce42fd5e242124d1297e78a1a2 |
| markets/facts.jsonl | 38db35a95547eaef3478ade85c98a070e701f9f447832cc7950efb3d3413c9a3 |

Each results.jsonl object identifies its domain and original one-based line. The status is matched for completed checks, unavailable for failed source retrieval, mismatch for failed assertions, or partial for incomplete parsing or supporting metadata. A changed document layout can also trigger an assertion and warrants inspection.

## Checks and limits

* Each company quote appears after normalizing HTML and whitespace. The script compares the current-period value, units and reporting period to the filing and joins the accession to the issuer's SEC submissions index for form and filing date. Company visibility starts at 05:00 UTC on the next date. NVIDIA fiscal Q4 comes from the GAAP table of the earnings exhibit. Uber's annual filing explicitly says fourth-quarter 2025 MAPCs were 202 million. Uber prints the newer year second in its comparison. Other issuers place the current figure first. Reported expenses, unfinished assets and user metrics have narrower meanings than some of the events they inform.
* Each Binance ZIP contains one SOLUSDT daily CSV. The UTC start and inclusive final microsecond match the stated Sunday. Column five equals the stored close exactly. Each HTTP Last-Modified header agrees with the cited Monday time. The visibility bound is Tuesday 00:00 UTC. USDT prices represent one venue.
* The SEC EntityCommonStockSharesOutstanding entries agree on shares, as-of date, accession, form and filing date. The filing dates also match NVIDIA's submissions index. Availability is midnight UTC two dates after filing. Cover-page counts may be rounded.

These checks establish agreement with retrieved documents and the stated date buffers. Header timestamps and filing dates cannot establish the exact historical moment a particular response became downloadable. No assessment of market resolution, cutoff routing or outcomes was made.
