# Candidate wording and independence review

Fourteen candidates span 60 checkpoints and 199 timeline entries. The structural checks passed. No exact parent, family or normalized question duplicate surfaced in the comparison. Seven targets warrant further review as distinct questions. This is a proposed research grouping, without approval for evaluation or any change to the underlying files.

## Provisional distinct targets

Six contracts belong to the same KXUE series. Four ask about February 2026. Country differences separate their targets, while common economic shocks and similar prompts can correlate results. Report a sensitivity analysis treating these six as one group. Confirm the authoritative release, adjustment convention, precision and revision policy for each before adjudicating. In all threshold questions equality fails the strict comparison.

| Parent | Wording and source assessment |
|---|---|
| KXUE-CAN27BEL | The condition is any monthly Canadian Labour Force Survey release after issuance and before January 1, 2027 below 6.5%. Preserve the issuance instant on May 5. The question's date alone could exclude part of that day. Bank of Canada survey expectations and commentary give partial context. A complete release-by-release LFS history is necessary to establish whether the event remains open at each checkpoint. |
| KXUE-BR26FEB | Above 5.6% for February. Specify the rolling three months ending in February if confirmed by terms. IBGE monthly and Q4 evidence overlaps. Earnings offer indirect context. An initial zero bid limits liquidity. |
| KXUE-FRA26APR | Use Q1 2026 and above 7.9% from the rule, despite APR in the identifier. Eurostat monthly rates, especially youth rates, differ from a national quarterly estimate. Recruitment and construction are proxies. |
| KXUE-JPN26FEB | Above 2.6% in February. Lagged Cabinet Office reports and January seasonally adjusted unemployment are relevant. Corporate investment and exports are indirect. Check the adjustment convention. |
| KXUE-MEX26FEB | Above 2.4% in February. INEGI headline monthly estimates offer the closest evidence. Quarterly and December readings overlap. Sector employment indices cannot substitute for the national unemployment rate. |
| KXUE-UK26FEB | Above 5.2% for February. Clarify the ONS rolling period. An earlier October–December reading of 5.2% concerns another window. March employment survey evidence postdates the reference month and is indirect. |
| KXSAGDPQOQ-26SEP08 | South Africa Q2 growth strictly above 0.4% quarter over quarter. The question and primary rule align. PMI and Reserve Bank indicators cover parts of the economy with different lags. Confirm the national accounts vintage and seasonal treatment. |

## Separate analyses only

| Parent | Reason |
|---|---|
| KXESGDPQOQF-26JUN25 | Name the June final estimate explicitly after confirming terms. The question and primary rule leave vintage unspecified. Preliminary Q1 growth already appears at 0.6% in two Eurostat reports. This tests a revision above that level. |
| KXHMONTH-26OCT | The prompt adds NOAA global land-and-ocean context to the primary rule. Daily ocean anomalies use another climatology. Confirm rank and tie treatment. The candidate notes put contractual trading end on October 31, about 34 days after opening. Exclude under a 42-day actual trading criterion, even though metadata spans longer. |
| KXMORTGAGERATE-26DEC | Above 6.9% at any time in 2026. Weekly Freddie Mac 30-year observations directly apply. Check earlier weeks for prior crossings. Two November weekly training targets use this same series. |
| KXADP-26JUL | Put private payrolls and the strict 50,000 threshold in the question. The primary rule supplies the threshold. Avoid double-counting industry components or revisions. July BLS payrolls are a different measure for the same economy and month in training. |
| KXFOMCDISSENTCOUNT-26JUN | The clarified question correctly fixes zero dissents and June 17. Prior voting rolls directly describe voting history. Minutes include nonvoters, and CPI and jobs are indirect. Fed rate training questions share policy context. |

## Hold for rule review

* KXFEDEMPLOYEES-27FEB asks broadly about cuts. The rule concerns a net federal count relative to December 2025. January payrolls of 2.686 million imply a 52,000 drop against the initial 2.738 million baseline but 34,000 within the January release. Resolve the baseline and possible prior crossing before use. Gross flows cannot answer the question.
* KXLAYOFFSYINFO-26 uses 447,000 in the primary rule despite 494000 in the ticker. Replace the generic tech comparison with the explicit Information industry condition after verifying the historical correction, effective date, adjustment basis and revisions. JOLTS Tables 5 and 12 overlap. This candidate shares the March 13 JOLTS release with federal employment. Training includes other JOLTS variables.

## Replay and limitations

From this directory run `python3 -B audit.py | diff - findings.jsonl` with assertions enabled and the same workspace. The script runs a copy of the structural checks scoped to the 14 listed files, checks the selected local snapshots and prompt headers, and recomputes the complete eligible timeline at each quote and checkpoint. It searches full and pilot checkpoints, three simple verification splits, prior extension events and queue, and the test inventory, using identifiers and available question text only. The output records the search terms, matched questions, selected related examples and shared exact evidence URLs, hashes or texts. The country searches test both geography and labour terms. The housing search found two related questions.

This review compares local primary rules and supporting notes. It does not certify historical full terms, secondary rules, daily trading availability, raw source values or statistical independence. Rephrased or differently identified overlaps can evade the search. Retrospective market selection and window placement can depend on observed closing times. Never include those times in prompts. No labels, forecasts or scores were used.
