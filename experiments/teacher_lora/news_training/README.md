# News-based LoRA training data

Training packets that look like the fresh test batches: the crowd snapshot is 21 days
before the forecast cutoff, and every claim was published strictly inside that window.
Only packets with 2+ claims are kept, matching the frozen claim-count rule.

Questions come from the train and validation splits of `updated_teacher_packets.zip`.
No event or family appears in `fresh_batch_2026_12.zip` or `fresh_batch_2.zip`;
`build_training.py` asserts this.

## Files

| File | What it is |
| --- | --- |
| `price_requests.jsonl` | 514 Kalshi/Polymarket questions and their new snapshot times |
| `slice.json`, `news_notes.jsonl` | 79-family slice and hand-collected news claims (44 questions) |
| `fred/` | Copies of FRED series (DOL claims, EIA gas/diesel, Freddie Mac PMMS, BLS CPI/PPI/payrolls/JOLTS) and the BLS 2026 release calendar |
| `official_claims.py` | Turns those series into dated claims using each publisher's release schedule |
| `official_claims_all.jsonl` | Claims for all 514 questions; 112 have 2+ |
| `label_rule.py` → `official_labels.jsonl` | Fixed vote rule that labels the 112 official-release questions |
| `news_labels.py` → `news_labels.jsonl` | Hand-written teacher judgments for the 11 news questions with 2+ claims |
| `crowd_prices.jsonl` | Crowd price at each `snapshot_utc` for all 514 questions (427 found), from the handoff session |
| `build_training.py` → `news_training.zip` | `train_labels.jsonl` (packet + teacher answer per row), an empty `validation_labels.jsonl`, `manifest.json` |

## Labels

123 questions were labelled: 112 from official releases and 11 from news. Shifts are
+0.1, −0.1 or 0 log-odds, and every answer passes `runtime.parse(..., legacy=True)`.

`news_training.zip` keeps the 70 that have a crowd price at the snapshot inside the
3–97% band. All 70 are from the train split.

| | raise | lower | hold | questions | families |
| --- | --- | --- | --- | --- | --- |
| news_training.zip (train) | 23 | 24 | 23 | 70 | 53 |

53 labelled questions were dropped:
- **No crowd price (51):** the weekly Kalshi markets (jobless claims, gas, diesel, mortgage rates, MBA) open only about a week before release, so they have no price 21 days before the cutoff.
- **Outside the 3–97% band (2).**

None of the validation-split questions survived, so the ZIP has no validation rows. Use a slice of the train rows or the fresh batches for validation.

`label_rule.py` gives each in-window release a vote for the YES side:
- **Weekly series:** the move from the value known at the snapshot to the newest in-window value, above a noise floor.
- **Linked series:** the same move with a sign, for example mortgage rates for housing questions or jobless claims for payroll questions.
- **Monthly BLS releases:** hot, cool or neutral bands. Monthly inflation questions compare the CPI print with the question's own threshold.

The net vote sets the shift. Fed "no change" questions are always held.

## Limitations

- **Outcomes seen:** the FRED downloads also showed values after the cutoff. I saw them while building the claims, which is why those 112 labels come from a fixed rule rather than judgment.
- **Revised values:** FRED values are the current, revised vintage, not the first print. Weekly claims revisions are usually a few thousand.
- **Release times:** these come from each publisher's fixed schedule (DOL Thursday 8:30 ET, EIA Monday 5 PM ET with holiday slips, PMMS Thursday noon ET) and from the BLS calendar pages, not from a timestamp on each release.
- **Proxy series:** some links are indirect. EIA gasoline stands in for the AAA average, and mortgage rates stand in for housing questions.
- **News claims:** these came from web-fetch quotes, and search-result titles can reveal outcomes, so their selection is not fully blind.
- **Crowd prices:** these are Kalshi hourly bid/ask midpoints or Polymarket CLOB prices at or before `snapshot_utc`. No outcomes were recorded.
