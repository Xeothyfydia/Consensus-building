# Market observations

Run `python gather.py` here with curl, network access and the local test inventory. Each row applies to one event. Keep a row for a checkpoint only when its published_by timestamp is strictly earlier than both crowd_observed_at_utc and as_of_utc, comparing timezone-aware timestamps. The file itself spans all checkpoints. Apply any additional visibility lag separately.

The period is the date of observation. Availability uses UTC midnight after a buffer. Only these two sources appear in `facts.jsonl`.

* Binance provides the HTTP Last-Modified time for each Sunday archive. Only archives modified by the end of Monday UTC qualify, with visibility from Tuesday. SOL is quoted in USDT on one venue.
* SEC reports the filing date and accession for each NVIDIA share count. Visibility starts two calendar dates after filing. Counts may be rounded and are specific to the cover-page date.

Three historical tables supply additional observations in `proxies.jsonl`. Their availability dates are inferred from normal reporting schedules. They lack archival proof of the original version and may include later corrections. Exclude these series if strict vintage proof is required.

* ChartExchange records NVDA Friday closing prices. Visibility starts Sunday UTC. Prices and reported shares are separate inputs. The historical page rolls forward, so older data may disappear.
* EIA RWTC measures Cushing spot prices. It serves as context for front-month futures. Only full five-observation weeks qualify. Friday values receive a 14-day buffer.
* Box Office Mojo reports domestic cumulative gross through Sunday for Project Hail Mary and The Super Mario Galaxy Movie. Rows marked estimated are excluded. Visibility starts Wednesday UTC. Each film's observations are cumulative and must never be summed across weekends.

Weekly samples are distinct dates. Dates around holidays may be missing. The script reads only the designated observation columns from historical tables for output. No derived capitalization, currency conversion or forecast is included.
