# Fiscal, oil and wealth evidence

The 38 observations in `facts.jsonl` cover all five assigned event keys. Match on exact event key. Require `published_by` strictly before the quote and checkpoint, with at least 24 hours before the checkpoint. This gives 24 covered checkpoints, with new observations in 16 of 19 successive intervals.

| Event | Counts by checkpoint in time order | New intervals |
|---|---|---|
| 2025 tariff revenue, 0x53700… | 5, 6, 7, 8 | 3 of 3 |
| 2025 tariff revenue, 0xfd94e… | 4, 5, 6, 8, 8 | 3 of 4 |
| 2026 tariff dividend | 3, 4, 6, 7, 8 | 4 of 4 |
| China strategic inventories | 4, 6, 6, 6, 8 | 2 of 4 |
| Richest person in March | 1, 2, 3, 5, 6 | 4 of 4 |

## Treasury release dates

Each monthly net customs figure comes directly from the first dollar column of the Monthly Treasury Statement receipts table, in millions. The second and third columns are fiscal year-to-date comparisons. Each proof links to the corresponding Forex Factory calendar week. The historical US Federal Budget Balance entry (event series 322) has an actual value and a date. The calendar balance agrees with the statement’s signed monthly total surplus or deficit within $50 million, the rounding tolerance for tenths of a billion. The release bound is 23:59:59 UTC on that date. The October 2025 statement matches the November 25 entry for a $284.4 billion deficit. The calendar notes a 12-day shutdown delay. These are independently corroborated release dates. Do not also include the earlier proxy rows in `../macro/treasury.jsonl`.

Both tariff revenue keys omit the baseline June report. Both stop at November 2025 to avoid including the last month of the target year. The dividend key uses September 2025 through April 2026 receipts as funding context only. No annual total, per-person amount, distribution status or spending authority is inferred.

## China

The National Bureau of Statistics reports monthly crude production and refinery processing for industrial enterprises above designated size. Each bound uses the end of the later archive URL date or printed report date in UTC. These observed flows provide supply and demand context. They do not measure strategic stocks. Imports, exports and commercial stock changes would also matter. The September EIA Short-Term Energy Outlook tables reviewed did not give a separate China strategic stock level. Forecasts, inferred inventory levels and conversions to barrels are excluded.

## Wealth

Forbes Australia reports point estimates in USD. Period is the article’s initial publication date in UTC. The availability bound uses the later of its publication and modification timestamps in structured article metadata. In particular, the January 22 article updated January 26 enters only at the February checkpoint. The review excludes company valuations, hypothetical future wealth, extrapolated values, live rankings and March observations. No outcome data or derived proxies are included.
