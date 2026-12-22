# Independent price2 check

All 37 readings matched. The input was `../../price2/facts.jsonl` with SHA-256 `aa37446ebeccecce1a101b3ced842357bef6cbc576503bbeea387aea5774f891`.

* All 28 EIA Weekly Petroleum Status Report Table 11 prices match the last numeric daily WTI Cushing cell in dollars per barrel. For April 2, June 18 and July 2 the next daily cell has a dash. The archive index and local PDF modification dates match the release days. Every availability bound is 08:00 UTC the following day. The archive index SHA-256 was `a735994bf1db75522bc91b4c257dd61dd3db8bec4982be23694edcd479227b7f`.
* All nine film figures match the Cume column in six Boxoffice Pro weekend tables. April 12 prints “Super Mario Galaxy Movie, The”. Each period is the publication Sunday and every bound matches the article modification timestamp. For instance, both April 26 estimates enter on May 4.

Run `python3 check.py "$(mktemp -d)"` here on Linux with Python 3.11+, curl, Poppler pdfinfo and pdftotext, and internet access. Reuse the directory for a cached replay. A failed check exits nonzero. Columns in results.tsv give one-based input line, period, UTC bound, value, extracted details and SHA-256 of source bytes. Dynamic responses can change.

Archive and modification dates support timing without establishing exact posting times or historical versions. Spot prices are indirect evidence for futures. Boxoffice Pro publishes interim studio estimates. This checks those reports only, without verifying against the market's named source The Numbers, evaluating eligibility or accessing outcomes.
