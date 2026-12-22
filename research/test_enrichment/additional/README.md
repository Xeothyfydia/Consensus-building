# Batch 6 · Canadian unemployment

This candidate has a new parent, KXUE-CAN27BEL, and a new family. It asks whether any Canadian Labour Force Survey after issuance and before 2027 reports unemployment below 6.5%. No Canadian unemployment target appeared in the full or pilot checkpoints, the three simple verification splits, the earlier extension pool or batches 4–5. Some existing targets concern Canadian interest rates, and batch 5 concerns a UK employment release. These targets share economic context. The independence check concerns the resolution target and parent, not statistical independence.

One contract for this parent was present in the local Kalshi screen. Of five candidate dates, three met the quote requirements. Each midpoint comes from the latest qualifying daily YES bid and ask close, with a spread at most 0.10 and age at most seven days.

| As of UTC | Quote UTC | Bid / ask | Visible facts | New labour information |
|---|---|---|---:|---|
| May 16 | May 15 04:00 | .39 / .40 | 5 | Q1 hiring intentions and labour index, March employment trend, output gap and job-finding conditions |
| June 6 | June 4 04:00 | .38 / .40 | 7 | April unemployment of 6.9%, employment rate change and youth unemployment |
| June 27 | June 25 04:00 | .35 / .40 | 8 | May unemployment fell to 6.6% after employment increased |

## Evidence timing and limitations

Statistics Canada release pages were inaccessible. The Bank of Canada reported the April and May rates in dated publications. The dates used here reflect those publications, so information enters later than its initial public release. In particular, the first checkpoint lacks the April observation and the second omits the May result, which did not qualify by quote time. The June 24 summary predates the final quote. Information availability is set to midnight UTC on the day following publication. The builder requires that time to be strictly before the quote and at least 24 hours before the checkpoint.

The eight entries come from six publications. The two April 20 surveys use distinct respondents. Their chart files and the April 29 Monetary Policy Report employment chart use release-specific IDs. The consumer index is a relative indicator. The jobs figures are monthly changes averaged over three months. The April 29 announcement and report index corroborate the publication date. Neither is used as prompt evidence. A shared publisher does not establish independent corroboration.

## Replay

Run `python -B build.py` here. This reconstructs the three JSONL files, checks chart values and validates all quote times, spreads and midpoints against the cached candles. The source manifest maps gzip file stems to URLs. Evidence hashes refer to the uncompressed bytes. The price hash references canonical exchange JSON, with the extracted daily series in candles. The optional `python -B screen_new.py` replays the original placement rule using /workspace/work/events-research helpers and the pre-existing metadata cache. Only the checkpoint input fields are intended for model consumption.

The search also found liquid contracts for France unemployment and Spanish GDP revisions. Their evidence was not fully investigated once the Canadian series was verified. This targeted pass is not exhaustive. No labels, predictions or scoring are included.
