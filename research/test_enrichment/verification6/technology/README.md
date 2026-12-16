# Technology source verification

All 48 lines of ../../tech3/facts.jsonl matched. They cover 30 distinct observations on 13 pages, with 18 repeat uses across events. The script pins the input SHA-256. It checks the cited documents directly without running the extraction builder or consulting outcomes.

From this directory run `python3 check.py "$(mktemp -d)" > /tmp/technology-replay.jsonl` with Python 3.11+, curl, Linux, English month names and network access. Pass an existing cache directory to reuse downloads. Results include one-based input lines and response SHA-256 hashes. Live content can change. A nonzero exit flags a changed input or any row requiring review. Missing text is marked partial for manual review, download failures unavailable and conflicting calendar checks mismatch.

* Lines 1–31 use the dated Google API release sections, including model identifiers for Pro and Flash Live. Preview and general availability are separate release stages. Version numbers are identifiers.
* Lines 32–36 use Anthropic's publication dates. The August 2025 and April 2026 revenue figures are lower bounds. February's $14 billion is the stated run rate. The two exceptions describe a negotiating position.
* Lines 37–42 distinguish OpenAI's February investment announcement and March committed capital at closing. They overlap. The post-money valuation and approximate revolving facility are separate measures.
* Lines 43–47 use Spaceflight Now's dateModified in UTC. The satellite counts are cumulative for 2026. Flight 12 has a dated caption. Flight 13 launched Friday at 5:51 p.m. EDT, July 24, the day before the Saturday report. Flight 14 launched Monday, September 28, the report date.
* Line 48 uses the MacRumors report of CNET and YouGov's online US adult survey. The percentage concerns interest in an Apple foldable device.

For all other sources the availability convention is 08:00 UTC the next day after the dated release. These checks establish what the cited pages currently report. They do not establish historical page contents or exact first publication times.
