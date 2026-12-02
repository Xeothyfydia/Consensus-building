# Crowd prices needed at the new snapshot times

Paste this to the handoff session (it can reach Kalshi and Polymarket).

For each market below, record the crowd probability at the snapshot time with the same method as the 2 Dec screen (Kalshi: hourly yes bid/ask midpoint at the last hourly candle at or before the time; Polymarket: last CLOB price-history point, fidelity 60, at or before the time). Do not look at or report outcomes. Also copy each market's full rules text verbatim. Return JSON lines: {event_key, crowd_probability, crowd_observed_at_utc, rules_text}.

| event_key | snapshot at or before (UTC) |
|---|---|
| polymarket:0x12dc2b61723b2a54fc1947a307389b5f32038e7a29a0e936ad1fe410b969d06a | 2026-10-03T10:00 |
| kalshi:KXHEADLINE-BON27DEC31-TAM | 2026-09-27T10:00 |
| kalshi:KXLEAVECONGRESS-26NOV | 2026-11-03T10:00 |
| kalshi:KXDANCINGWITHTHESTARS-26DEC31-EFRE | 2026-11-01T10:00 |
| kalshi:KXFDAANNOUNCE-BPC-26NOV01 | 2026-10-08T10:00 |
| kalshi:KXGRAMMYNOMAOTY-69-GRE | 2026-10-23T10:00 |
| kalshi:KXLASTEXAM-26DEC31-T60 | 2026-10-19T10:00 |
| kalshi:KXTRUMPHUANGBACK-27JAN01-27JAN01 | 2026-10-30T10:00 |
| polymarket:0x55cdf4418f38ae5a9a908fa8f944f5ac2ac257fd199f1edf8fed94591cf18e91 | 2026-10-18T10:00 |
| kalshi:KXKYBOURBONBARRELS-26DEC31-T17.0 | 2026-11-01T10:00 |
| polymarket:0xc288967f4bee42292b3c1516fe640c19d7805f8ed949bfcabf989b0eb5e70554 | 2026-10-22T10:00 |
| kalshi:KXBBSINGLE-26DEC05ALL-1T2 | 2026-10-28T10:00 |
| kalshi:KXBOND-30-CAL | 2026-10-23T10:00 |
| kalshi:KXNYCSUBWAY-26OCT31-A4400000 | 2026-10-10T10:00 |
| kalshi:KXSEXYMAN-26-NOA | 2026-10-03T10:00 |
| kalshi:KXSBUXA-28JANSTORES-41600 | 2026-10-05T10:00 |
| kalshi:KXSTRMRSOTY-26-ISH | 2026-10-20T10:00 |
| kalshi:KXRAV4MSRP-TOY-RAV4-2027-T32500 | 2026-10-12T10:00 |
| kalshi:KXCYCLOCOUNT-27JAN01-A30000 | 2026-10-02T10:00 |
| kalshi:KXDATACENTERMEASURES-26NOV03-JVL | 2026-10-11T10:00 |
| kalshi:KXISMPMI-26NOV-55 | 2026-11-07T10:00 |
| kalshi:KXAUCTIONRECORD-27-VIN-117180000 | 2026-10-26T10:00 |
| kalshi:KXWAITAKIBY-26NOV27-RVIN | 2026-11-03T10:00 |
| kalshi:KXWENBACONATOR-26DEC02-T8.73 | 2026-11-07T10:00 |
| kalshi:KXWINNIPEGMAYOR-26OCT28-SGIL | 2026-10-05T10:00 |
| kalshi:KXWYSUPREMECOURT-26NOV03-RJAR | 2026-10-11T10:00 |
