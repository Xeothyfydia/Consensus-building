# Resolved current-events candidates from May 2026 onward

Checked 17 November 2026. Joined ForecastBench question and resolution files by `(source, id)` across the 13 available LLM rounds from 10 May through 25 October 2026. Required `resolved: true`, binary `resolved_to`, and a matching market question. All 922 deduplicated question IDs have a recorded resolution date after their selected forecast round. These are market-question IDs, not 922 independent underlying events. There are 1,538 resolved round/question pairs before deduplication.

Inventory sources: 150 Manifold, 111 Metaculus, 475 Polymarket and 186 Kalshi question IDs. The full inventory includes sports and threshold markets; the 24-question shortlist emphasizes current affairs, policy, diplomacy and technology. Earliest matching round in the searched interval is shown, not question creation date.

Outcomes below reproduce benchmark labels, not independent fact-checking of each underlying event. Resolution date is the dataset field, not a guaranteed publication timestamp or the exact time the event occurred. Titles are abbreviated in chat; CSV/JSON preserve exact benchmark wording.

| Forecast round | Question | Recorded outcome | Recorded resolution date |
|---|---|---|---|
| 2026-05-10 | [Will the USMCA be extended promptly at its July 2026 joint review?](https://www.metaculus.com/questions/24819) | No | 2026-07-01 |
| 2026-05-10 | [Will the ceasefire between the U.S. and Yemen’s Houthis mediated by Oman be broken before June 2026?](https://www.metaculus.com/questions/37523) | No | 2026-06-01 |
| 2026-05-10 | [Will over 2/3 of EU member states recognize Palestinian statehood before July 2026?](https://www.metaculus.com/questions/38940) | No | 2026-07-01 |
| 2026-05-10 | [Will Jerome Powell cease to be Chair of the Federal Reserve Board of Governors before his term is up?](https://www.metaculus.com/questions/40695) | No | 2026-05-14 |
| 2026-05-10 | [Will Anthropic file an initial registration statement (S-1) with the SEC to launch an IPO, before July 1, 2026?](https://www.metaculus.com/questions/41206) | No | 2026-06-30 |
| 2026-05-10 | [Will the U.S. Supreme Court further cut back campaign finance limitations in National Republican Senatorial Committee v. FEC before January 1, 2027?](https://www.metaculus.com/questions/42088) | Yes | 2026-06-30 |
| 2026-05-10 | [Will the U.S. Senate pass another budget reconciliation bill before July 4, 2026?](https://www.metaculus.com/questions/43167) | Yes | 2026-06-04 |
| 2026-05-10 | [Will Waymo have a service area of 1,200 square miles before July 1, 2026?](https://www.metaculus.com/questions/43283) | Yes | 2026-06-30 |
| 2026-05-24 | [Will Donald Trump and Vladimir Putin meet in person before October 1, 2026?](https://www.metaculus.com/questions/43452) | No | 2026-09-30 |
| 2026-06-07 | [Will an AI created song chart on the Billboard Hot 100 before 2027?](https://www.metaculus.com/questions/40701) | Yes | 2026-08-07 |
| 2026-06-07 | [Labour Party leadership election before 2027?](https://www.metaculus.com/questions/40730) | Yes | 2026-06-22 |
| 2026-06-21 | [Will Keir Starmer cease to be Prime Minister of the UK during 2026?](https://www.metaculus.com/questions/40967) | Yes | 2026-07-20 |
| 2026-06-21 | [Will any U.S. state or EU member state restrict large-scale data center grid connections before September 2026?](https://www.metaculus.com/questions/43494) | Yes | 2026-08-10 |
| 2026-07-05 | [Will OpenAI publicly file an initial registration statement (S-1) with the SEC to launch an IPO, before September 1, 2026?](https://www.metaculus.com/questions/43841) | No | 2026-08-31 |
| 2026-07-05 | [Will Volodymyr Zelenskyy and Vladimir Putin meet in person before September 1, 2026?](https://www.metaculus.com/questions/43881) | No | 2026-08-31 |
| 2026-07-05 | [Will the US and India finalise a new bilateral trade agreement before August 2026?](https://www.metaculus.com/questions/43911) | No | 2026-07-31 |
| 2026-07-19 | [Will the IAEA conduct an on-site inspection at any of Iran's Natanz, Fordow, or Isfahan nuclear sites before September 1, 2026?](https://www.metaculus.com/questions/44230) | No | 2026-08-31 |
| 2026-07-19 | [Will the Lebanese Armed Forces deploy to the initial two pilot zones in southern Lebanon before September 2026?](https://www.metaculus.com/questions/44358) | Yes | 2026-07-28 |
| 2026-08-16 | [Will Starlink's website show India as a country with Starlink availability before September 2026?](https://www.metaculus.com/questions/43709) | No | 2026-08-31 |
| 2026-08-16 | [Will the United States launch an attack against JNIM in Mali during August 2026?](https://www.metaculus.com/questions/44919) | No | 2026-09-01 |

| 2026-09-13 | [Will Olivia Chow win the 2026 Toronto mayoral election?](https://www.metaculus.com/questions/44913) | Yes | 2026-10-25 |
| 2026-09-27 | [Will there be a nationwide anti-government uprising in Russia between September 20 and November 1, 2026?](https://www.metaculus.com/questions/43304) | No | 2026-10-31 |
| 2026-10-11 | [Will the U.S. Department of Commerce complete a new census before the 2026 midterms?](https://www.metaculus.com/questions/40238) | No | 2026-11-02 |
| 2026-10-25 | [Will Democrats win the U.S. Senate in 2026? [Yes: Democratic Party]](https://kalshi.com/markets/controls/x/controls-2026) | Yes | 2026-11-04 |

## Source and files

Pinned upstream commit: `30c9706dd9d73509660f8983178ebec94afbc8c0`.
[ForecastBench datasets](https://www.forecastbench.org/datasets/). Each CSV row links to the exact pinned upstream question and resolution files.
`data/retrospective-candidates/market_inventory.csv` contains the 922-ID broad inventory; `current_events_shortlist.csv` contains these 24 entries. The JSON file preserves source question criteria and resolution records.

## Before evaluating models

This is a candidate list, not a completed historical evidence corpus or a leakage-audited benchmark. Recover the question version and news/analyst corpus that existed at the simulated forecast date. A dated filename in the current repository alone does not establish that all its text is unchanged since publication. Check actual event timing, cancellation/reversal rules, source-platform resolution and related-market dependence before final selection. Keep labels out of model prompts and retrieval. Both AI 1 and AI 2 must use temporally eligible model versions; a modern consensus summarizer could introduce outcome knowledge too.

All selected forecast rounds postdate Gemma 4's April 2026 public release. That helps with weight contamination only if the served endpoint is the original fixed release, without later tuning or hidden retrieval. No inference or paid APIs were used in this lookup.
