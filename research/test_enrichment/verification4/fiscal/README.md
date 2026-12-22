# Independent fiscal3 source check

All 38 input rows matched. The three tariff-related keys share observations, so 24 Treasury rows represent 13 distinct months. Eight Chinese oil readings and six Forbes estimates bring the distinct total to 27. No transcription or date discrepancies appeared.

Run `python3 check.py "$(mktemp -d)"` here with Python 3.11+, curl, Poppler pdftotext, internet access and assertions enabled. Reusing a directory reuses cached responses. The script exits nonzero on failure. Input SHA-256 for `../../fiscal3/facts.jsonl` was `f4b00b303fcf7818a7451edff4d0f84bcc4169a40650c2bae71a494919b5ce19`. Each results.txt line gives the one-based input line, period, bound, extracted evidence and SHA-256 pairs (URL digest followed by response digest) for the primary source and, where applicable, calendar. Dynamic pages may change byte hashes. The script checks content.

* Each Monthly Treasury Statement Table 3 monthly customs amount agrees exactly with Table 4 net receipts in USD millions. October 2025 gross 33,090 less refunds 1,737 gives 31,353 from rounded components. Both tables print 31,354 net, consistent with independent rounding. The check allows one million only for the component calculation. The Forex Factory US series 322 timestamp falls on each stated UTC date and its actual agrees with the signed statement balance within $50 million, including October's delayed November 25 release. This secondary calendar supports day-level timing. It cannot establish when each PDF version went online.
* Chinese National Bureau of Statistics production and processing quotes match, with bounds at end of the later printed or URL day. These flows cannot establish strategic stocks.
* The Forbes Australia text and structured publication and modification times match the six reported estimates. The January 22 article uses its January 26 update. This confirms attribution, without independently valuing assets.

This checks cited reports as retrieved. Historical versions, checkpoint routing, market interpretation and outcomes are outside this check.
