# Epoch-2 follow-up coverage

The target is 40 fresh questions for comparison with the frozen +0.221 log-odds shift. The follow-up holds 40 verified questions across 39 recorded event families. The original model-development and diagnostic test splits are frozen at commit `fc79add` (301 records).

The 40-question follow-up target is met. Newly selected families were compared with the frozen 301-record splits, and original platform prices and rules were checked for each admission.

The election-emergency, Carlson, and coup questions were already included in the optional expanded training snapshot. Their follow-up scores are only a holdout for the original frozen checkpoint and baseline.

The two BTF-3 additions cover the Colombian presidential first round (Iván Cepeda finishing first, 87.5% Polymarket Yes) and the Venice mayoral election (Andrea Martella winning, 86% Polymarket Yes). Both families and topics were checked against all 301 frozen records. The Cepeda question also appears in the expanded training split, so it is a holdout for the original frozen model only. The Venice question is in the verified test split.

The British Columbia Conservative leadership election adds one distinct family. Caroline Elliott’s Polymarket Yes price was 76% at 2026-05-16 08:10:07 UTC, before the benchmark cutoff. The pinned pre-cutoff overview and native settlement passed the individual checks. The Maine gubernatorial primary remains outside the follow-up because the frozen splits already cover the same gubernatorial race.

The May 25 Bank of Israel rate decision adds one distinct family. The Polymarket Yes price was 78.5% at 2026-05-16 08:00:10 UTC. The dated April minutes establish the prior 4% rate and the Bank’s May 25 release confirms the cut to 3.75%. The contract also settled Yes.

The uploaded ForecastBench collection yielded the September U.S.–Canada bilateral tariff agreement question. The native Polymarket history put Yes at 3.75% at 2026-09-23 23:59:29 UTC and the native market settled No. This is a September bilateral tariff announcement target, distinct from the July USMCA joint-review question. The upload’s 6.5% daily snapshot differs from the native value at the selected cutoff and is recorded in the candidate audit.

The uploaded ForecastBench Bulgaria presidential-election contract adds one family. Iliana Yotova’s Kalshi Yes midpoint was 90.95% at 2026-10-10 00:00 UTC. Kalshi finalized Yes, and Bulgaria’s electoral commission declared her elected after the November 1 runoff. The upload’s 89% daily observation is retained in the audit.

Two further ForecastBench additions use native Metaculus histories. The August 30-year U.S. Treasury yield threshold question had an 80% Yes community forecast at the chosen cutoff. The Monsanto v. Durnell decision question had a 60% Yes native community forecast, with the uploaded 55% daily snapshot kept in the audit. Both settled Yes on Metaculus. Monsanto shares a family with the provisional BTF-3 row and counts once in the follow-up.

The final expansion added 23 questions from the uploaded ForecastBench collection. It includes market and economic indicators, technology products and filings, and political and regulatory events. The native Metaculus rule and its fine print are retained together for these uploads. Forecast values are sourced from native history at the selected pre-resolution cutoff, with original uploaded daily values retained in the audit.

Waymo service area remains pending. Waymo announced a staged May expansion, but the timestamp at which the qualifying public driverless area reached 1,200 square miles under the forecast’s methodology has not been established relative to the June 12 cutoff.
