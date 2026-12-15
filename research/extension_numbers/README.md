# Numeric audit of the three held-out extension batches

Based on 18a3491. Research only. No labels, outcome files or changes to frozen inputs. The JSONL spans multiple dates. Never pass it wholesale to a checkpoint. Filter by exact membership in eligible_checkpoints and read only the relevant supplemental values.

All 27 source digests matched. All 27 dated claims were consistent with their sources and all 12 checkpoint inputs included the expected dated text under the existing availability rule. The manual comparison used the CSU seasonal forecast tables, NOAA outlook summary and ENSO discussion text, Arizona Current rows and recomputed MASIE counts. Replay checks the key numbers, issue dates, original digests and visibility, including a byte comparison of the rebuilt evidence. It does not validate market quotes or independently establish first public access.

| Series | Existing releases | Additional releases | Additional measurements |
| --- | ---: | ---: | --- |
| Atlantic | 7 | 2 | CSU seasonal hurricane days and major hurricane days, NOAA activity probabilities, CPC Niño-3.4 anomalies |
| Arizona | 9 | 4 | All weekly reports April 7 through June 30, including the previously skipped weeks with unchanged D2 through D4 shares |
| Arctic | 11 | 10 | Saturday observations interleaved between Wednesday grids |

The July 9 CPC bulletin reported a weekly +1.2 °C anomaly. The August 13 bulletin reported a July monthly +1.4 °C anomaly. These averaging periods differ. NOAA's activity probabilities describe season categories. Arizona figures are cumulative percentages of state area except for the drought-free column. MASIE uses the flag labelled sea_ice on the Northern Hemisphere 4 km grid. Counts are a separate indicator from Sea Ice Index square kilometres. Repeated releases and extra measurements on the 16 existing non-grid sources are correlated.

## Timing

For printed dates, the original proxy is midnight UTC immediately following the issue date. The supplemental filter adds 12 hours for time zones. For grids, publication_date is the UTC date of HTTP Last-Modified, checked against NetCDF creation and coverage metadata. The supplemental filter adds 24 hours for possible distribution delays. These are retrospective proxies. Neither confirms the precise moment of public release. Both the quote and checkpoint must be strictly later than the buffered time.

Only masie-2026245 has no eligible checkpoint under that extra margin. Its September 3 archive timestamp of 13:28:16 UTC was 14h31m44s before the September 4 quote. It is retained for audit only. The frozen timeline remains unchanged.

## Replay

Use Python 3.11+ with numpy and h5py, curl and Poppler pdftotext in an English locale. From this directory run

```sh
python replay.py /tmp/extension-cache
python replay.py /tmp/extension-cache --offline
```

Use a dedicated cache directory. The first command downloads the 43 public files and headers. The second reuses them. A source revision, changed Last-Modified, or extraction difference can fail the comparison. Inspect differences before intentionally regenerating with --write.
