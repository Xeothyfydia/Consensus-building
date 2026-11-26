# BTF-3 binary expansion

Hugging Face revision: `dab8b6c08757dbfcd72a94e85908bd726e8f1a40`. The binary configuration exposes a single upstream split, `test`, of 1,471 rows. The schema includes a question UUID, title, resolution criteria, background, historical reference and cutoff dates, binary resolution and explanation, and two SOTA fields. This review used DuckDB against the SHA-256-verified binary Parquet after the `datasets` installation ran out of workspace space. The upstream test split is independent of the repository's split assignment.

This is a targeted screen of ten resolved current-events rows, using existing Kalshi match leads, Metaculus searches and Polymarket alternatives. The rest of the BTF-3 inventory did not receive event-by-event platform verification in this pass.

| BTF-3 question | ID | Disposition |
|---|---|---|
| Iván Cepeda first-round vote plurality | 98e04788-6997-559b-8cc3-e4060da67a34 | Added. The [Polymarket contract](https://polymarket.com/event/colombia-presidential-election-1st-round-winner/will-ivn-cepeda-castro-win-the-1st-round-of-the-2026-colombian-presidential-election) measures the same first-round plurality. The round took place on schedule and De la Espriella led without a tie, so the differing fallback provisions did not affect the label. |
| Paloma Valencia top two | 09517ada-d4ba-5522-aabb-59b83d5774a6 | No usable match. Kalshi's second-place contract is narrower. The Polymarket candidate-pair contracts opened May 13 and are narrower as well. |
| Keiko Fujimori runoff plurality | a7698b19-7df7-5ddf-8366-756fd5db4df3 | Overlaps the frozen Peru election family. The runoff against Roberto Sánchez is already represented by the Sánchez winner question. |
| Chatrie Supreme Court disposition | 044eca74-078c-5b13-97a8-643d48941987 | No usable match. Kalshi measures a Fourth Amendment violation and opened after the BTF-3 cutoff. |
| Keir Starmer serving on July 1 | 2f23efc6-8d96-5548-9e68-2ca30fd5f9db | No usable match. Kalshi counts announcements of future departure, while the benchmark asks who holds office at a specific time. |
| María Corina Machado return to Venezuela | b8a571c0-68ac-5dac-bb98-da79a6a0920d | No usable match. The Polymarket deadline is June 30 at 11:59 p.m. Eastern and its opening boundary is market creation. BTF-3 uses May 10 through July 1 UTC; the different window can change the result. |
| Swiss referendum majority of cantons | 297aef8b-6fa0-5ee0-888f-0a0774b1661a | No usable match. The located Polymarket question concerns overall passage rather than the cantonal majority alone. |
| Josh Turek June 2 primary | 3862b725-0251-54b6-8b19-3a676449c86a | Related nomination contract identified. Held for exact primary-versus-nomination rule and identity checks and independent pre-cutoff history verification. |
| Franck Emmanuel Biya appointment | 000440d4-ff07-5eb8-a8dd-409dac11db84 | No matching crowd contract found in the checked leads. |
| Paul Biya appoints a vice president | 20aa3e9e-7865-5dec-90da-5515103fdbbe | No matching crowd contract found in the checked leads. |

The admitted row uses the BTF-3 reference time as UTC, independently pinned pre-cutoff background, and the last hourly Polymarket history observation returned before the cutoff. The observed market price was 87.5%. The market history is a price-based crowd proxy. BTF-3 SOTA fields are absent from the export. The existing family split function assigns the Colombia family to training. No related event was found in the three frozen verification splits at `fc79add`; this record was kept in training and was not added to the epoch-2 follow-up.

## Unverified expansion preview

The [candidate preview](btf3_expansion_preview_DO_NOT_PROMPT.jsonl) contains **809 unverified BTF-3 rows** for initial sizing. It uses the repository's existing topical title screen, requires a binary provider label and a past expected resolution date, and removes normalized exact-title matches, already admitted BTF-3 IDs and the previously confirmed Peru overlap. The screen set aside 660 out-of-scope titles and two existing overlaps from the 1,471 source rows. Similar questions can still cover the same underlying event, so 809 counts question rows, not independent events.

| Platform search status | Questions |
|---|---:|
| Cached platform leads to check | 22 |
| Previously identified rule mismatch | 4 |
| Earlier search found no usable match | 2 |
| Platform search still needed | 781 |

Cached leads are similarity matches and can have different dates, entities or payout criteria. The preview includes each source question's ID, criteria, background, dates, provider label and lead references where available. Its crowd fields are empty until verified historical data is found. Provider backgrounds and labels still need review. The 809 rows are a screening pool; the number ultimately eligible for addition cannot yet be estimated from the match evidence. This preview is outside the training and evaluation exports.

## Provisional crowd prices

Three of the 809 preview rows now have timestamped historical market prices. The preview saves each source URL, raw payload hash, contract ID and observation time. The Deb Haaland and Josh Turek probabilities come from nomination markets and carry a provisional mapping note for the corresponding primary questions. Other rows still have null crowd values. The cached search leads were used to prioritize this pass. This is partial coverage of the preview; the rows without a probability have not all had a fresh platform search.

## Preview filtered to rows with crowd data

The current preview retains nine unverified rows with pre-cutoff crowd prices. Six prices were added to the three already populated. The Bank of Japan and Bank of England estimates use synchronized Kalshi midpoint sums across disjoint hike brackets. The England quotes are wide and the preview records both the component quotes and the summed bounds. The remaining 800 rows were removed from the current preview and remain recoverable from its original commit `fdd8b75`. Blank rows include questions outside the targeted lookup coverage, so removal means a usable price was not obtained in this pass and does not establish that no market exists. Active verified splits and the frozen follow-up were not changed.

## Expanded Kalshi and Metaculus cross-check

Compared all 809 questions in the original preview with 2,204 indexed contracts from the 13 pinned ForecastBench files and the cached 54-series Kalshi catalog. The comparison ranked title leads for review. Similarity was used for discovery only, and the inventory does not cover every platform contract. Added two provisional Kalshi prices after inspecting the native contract or bracket descriptions and retrieving pre-cutoff hourly candles:

- California's June 2 gubernatorial primary advances two Democrats, 24% from `KXGOVCAPRIMARYPARTY-26-2D`.
- Reserve Bank of Australia raises its policy rate at its June meeting, 17.5% from synchronized midpoint quotes in the two hike brackets of `KXCBDECISIONAUSTRALIA-26JUN16`.

Samsung's strike contract opened after the relevant benchmark cutoff or lacked a usable pre-cutoff observation under the checked route, so it was not added. The ranked Metaculus leads reviewed in this pass did not supply a new matching question with a usable probability. The preview now has 11 unverified questions with historical crowd data, six from Kalshi and five from Polymarket. One additional BTF-3 question (Cepeda) is already in the verified corpus with a Polymarket price. These counts are observed matches, not an estimate of all platform coverage across 1,471 binary rows.

## Targeted follow-up search

Added the May 15 Senate confirmation of Kevin Warsh using the corresponding Polymarket Yes price before the May 7 BTF-3 cutoff. Other Warsh rows either repeat that target or differ in deadline or swearing-in requirements. The Swiss Metaculus referendum lead requires both a national and a cantonal majority, while the BTF-3 question asks for the cantonal majority alone. The Iran ceasefire search did not supply a pre-cutoff quote for the benchmark's continuous May 1–31 trigger. This is a targeted follow-up, with the rest of the pool still incompletely searched.

## Monsanto price lookup

Added the historical Polymarket price for the Monsanto v. Durnell FIFRA preemption question as a provisional lead. Its December deadline is later than the benchmark's July 1 deadline, but the Court issued its opinion on June 25. The first Metaculus contract, 37117, is annulled. Its replacement, 43682, opened after the May 14 BTF-3 cutoff. The mifepristone and reconciliation leads found in this pass have different triggers or dates.

## Exact Bank of Japan target lookup

Added the Kalshi 25-basis-point June Bank of Japan contract as a provisional price match to the question about reaching a 1.0% target from 0.75%. The two records about this meeting share an underlying event. The preview records the different rescheduling and target-range rules. The other court and international-policy leads checked in this pass did not produce a usable same-target observation.

## Broad Polymarket and Manifold search

The binary Parquet for BTF-3 revision `dab8b6c08757dbfcd72a94e85908bd726e8f1a40` contains 1,471 rows. Its SHA-256 is `19426148d7445c09af212fd7d92a97b030885f847cedbf1032d63e02211bba7f`. This pass recovered the 809 scoped questions from `fdd8b75`, checked the 14 existing preview rows for event-family overlap, and submitted all other 795 to Polymarket Gamma and Manifold search. This supplements the earlier Kalshi and Metaculus catalog comparison. The live Metaculus search endpoint returned HTTP 403. Individual public question pages are a separate lookup route.

| Search result among the 795 | Questions |
|---|---:|
| Added to preview | 3 |
| Rule mismatch recorded | 13 |
| Observed contract opened after cutoff | 2 |
| Title lead still needs adjudication | 454 |
| Search returned no usable title lead | 190 |
| Polymarket search still errored after retry | 133 |

The [per-question search audit](btf3_crowd_search_audit_DO_NOT_PROMPT.jsonl) records query text, ranked leads, retries and reasons where reviewed. The added prices are Caroline Elliott at **76%**, Gregg Hull at **74%**, and Nirav Shah at **35.5%**. Each uses the last available Polymarket Yes price returned by the CLOB endpoint with one-minute fidelity over the 24-hour query window ending at its BTF-3 cutoff. The contract and price-history responses are stored with hashes. Outcome and background verification remain separate.

The conservative target count started at **8 distinct events**, including the verified Cepeda event, and reached **11** (5 Kalshi and 6 Polymarket). All three additions contribute to the qualifying count. Hull supplies the qualifying observation for the same-date New Mexico gubernatorial primary family already represented by Haaland's provisional nomination mapping. Across all priced preview rows and Cepeda there are now 18 questions in 14 underlying event families, including three families whose only prices have provisional rule mappings. Event IDs and count flags are in the preview. The verified exports were held fixed. The search has outstanding title leads and access errors, so these figures do not establish the maximum size of the expansion.

## Historical catalog and source recovery pass

The qualifying count rose from **11 to 12 distinct events** (5 Kalshi and 7 Polymarket). The existing Texas Senate runoff row now counts. Its 57% Polymarket Yes observation was recorded on May 3 at 09:00:07 UTC, after the March primary had fixed Paxton and Cornyn as the runoff candidates and before the BTF-3 cutoff. The market tracks the primary winner. At that checkpoint the May 26 runoff was the remaining stage that determined that winner. The paired Cornyn row shares the same family. This was a mapping upgrade of an existing row.

The [catalog audit](btf3_crowd_catalog_search_DO_NOT_PROMPT.jsonl) screens the remaining 792 scoped source rows against 51,528 Polymarket contracts captured by the initial date-window catalog scan and 6,478 retrieved Kalshi contracts. The catalogs are partial. The first Polymarket download reached the local disk limit, and 3,170 of 4,010 Kalshi series lookups encountered HTTP 429 or 503. The audit contains 716 rows with ranked leads awaiting contract review, 55 without a ranked lead above the screening threshold, and 21 individually reviewed dispositions. Rankings are discovery evidence.

The Andrea Martella Venice mayoral contract matches the election and candidate. Polymarket's historical price and trade APIs did not return source data in this pass. Vike shows a May 10 Yes fill at a displayed 85 cents and links the on-chain transaction, but the displayed time lacks a timezone and the available records do not establish the latest pre-cutoff observation. The price stays outside the preview pending a timestamped source. For Watson, the cached Polymarket observation is later than the BTF-3 cutoff and the contract has a different deadline. The current venue and mirror access errors block further source retrieval from the workspace, so the remaining leads cannot be treated as evidence that the pool lacks forecasts.

## Source retry and supplemental question screen

The Polymarket history retry recovered the Venice mayoral race. Andrea Martella's Yes price was **86% at 2026-05-12 18:55:07 UTC**, 43 seconds before the BTF-3 cutoff. This was the latest observation returned by the official CLOB endpoint in the one-minute-fidelity query. The same candidate and scheduled first round and runoff are specified in the contract. The election occurred as scheduled. The event is now in the unverified preview. The distinct-event count rose from **12 to 13** (5 Kalshi and 8 Polymarket).

The separate [supplemental search log](btf3_supplemental_search_DO_NOT_PROMPT.jsonl) records 630 other binary questions from the pinned BTF-3 release that were outside the first screened pool and passed a preliminary title filter. They still require topical and duplicate screening before admission. The Polymarket search calls returned 503 for this batch. Manifold returned responses for 174 and 503 for 456. Targeted searches independently found Starship Flight 12 and Tulsi Gabbard departure contracts. The retrieved sources did not establish eligible historical prices for those questions. The June Manifold Starmer submarket rules were recovered and do not specify the exact July 1 checkpoint. The ongoing search has access and review blockers.

## Shelved history lookups

Shelved three question rows covering Starship Flight 12 (launch and splashdown) and Tulsi Gabbard’s departure. The supplemental audit records the retry conditions. Reviewed seven other candidate contracts. The G7 attendance market opened after the benchmark cutoff. Six other leads had different payout conditions, including a brief encounter versus a formal Trump–Xi bilateral meeting and when the LIRR strike ended versus whether it began. The qualifying total remains 13.

## Additional payout-rule comparisons

Checked seven unshelved questions against market results or catalog rules. The seven checked mappings fail the rules comparison. They include Seoul’s final poll versus the election result, Roraima’s June supplementary election versus the October election, and the Georgia Republican primary first-round leader versus the eventual nominee. The qualifying count remains 13. The audit preserves the source links and the mismatch for each compared lead.

## Primary elections and other targeted leads

Reviewed six questions. The Kalshi Los Angeles runoff-advancement series is a lead for Spencer Pratt’s top-two finish. Its public May 27 quote is after the May 12 cutoff, and the native lookup returned HTTP 503. The located comparable Polymarket series opened after the cutoff. The separate Los Angeles 40% question, Galway West pact question and West Virginia court question had no usable match in this search. The Labour ballot and Georgia Democratic primary leads differed in payout terms. The count remains 13.

## Iowa Democratic Senate primary

The qualifying count increased to **14**, including five Kalshi and nine Polymarket events. The archived Polymarket Yes price for Josh Turek was **74.5% at 2026-05-13 23:00:11 UTC**, before the BTF-3 cutoff. The saved contract rules explicitly identify the winner of the Iowa Democratic Senate primary. Iowa Code §43.65, the final candidate list and the reporting on the June 2 primary reconcile this with the benchmark target. This qualifies an existing provisional row and leaves it in the unverified preview.

## Uploaded ForecastBench intake

The all-events CSV has 4,344 distinct venue IDs. All 172 rich CSV rows repeat IDs from that file. The 38 pair rows are comparison leads, including 34 flagged as duplicates by the uploader. They do not supply independent rows. Three of the 23 pairs marked as binary on both sides have conflicting labels and require native rule comparison before any merge.

The initial screen found 376 binary rows already represented by venue ID or normalized title in the existing candidate registry, 1,961 rows without a binary final label, 1,483 rows outside the May-onward resolution and snapshot window, and 450 rows outside the existing title scope. The 74 remaining rows are candidates for individual review, with cross-platform and underlying-event duplication still to check. One candidate, the U.S.–Canada tariff agreement, was independently verified using the exact contract, native price history, a pinned pre-cutoff background revision, and native settlement. The source CSV hash and uploaded daily snapshot are in the audit. This is a ForecastBench addition to the verified corpus and follow-up.

### Second ForecastBench intake review

The Bulgarian presidential election passed native-rule, dated background, native quote and official result checks. The September New Zealand rate contract remains outside the exports pending date reconciliation. The venue lists settlement at 14:46 UTC on September 1, which is 02:46 on September 2 in New Zealand. The central bank dates its decision September 2 and states generally that OCR announcements are published at 2 p.m. local time. The uploaded record gives September 1, so the public announcement time and venue chronology need to be reconciled. The qualifying follow-up now contains 15 questions.

## Post-April ForecastBench exports

The post-April all-events CSV contains 2,976 venue IDs, all present in the earlier upload. Its rich CSV repeats 100 of these IDs. The 35 cross-platform pairs include 31 uploader-flagged duplicate pairs and are comparison leads. Eleven questions not previously admitted passed individual verification, including Linux desktop share, U.S.–India trade, OPEC membership, the GPQA benchmark, and Starlink availability in South Africa. They use native Metaculus crowd histories, operative rules, final settlements, and dated background sources. All eleven were assigned to the training split, which now contains 239 questions. The validation, test, and frozen epoch-2 follow-up files are byte-identical to the prior versions. The California SB 253/SB 261 candidate still needs adequate dated background.

### Further post-April training intake

Added 10 verified questions to training, bringing the training split to 249. All additions have native Metaculus crowd history, operative criteria and fine print, final settlement, and pre-cutoff background. Added venue IDs: `metaculus:40281`, `metaculus:43360`, `metaculus:44239`, `metaculus:43900`, `metaculus:41805`, `metaculus:44241`, `metaculus:43435`, `metaculus:40238`, `metaculus:43853`, `metaculus:43479`. The California climate disclosure and Brookmont catastrophe-bond ETF questions remain outside the verified exports.

### Additional verified training admissions

Four post-April Metaculus questions passed individual verification and entered training. The California SB 253/SB 261 question uses the November 2025 Ninth Circuit docket order as dated background. The Brookmont catastrophe-bond ETF question uses the SEC-filed February 2025 prospectus. The James M. McDonald appointment and large data-center grid restriction questions use pinned contemporaneous background revisions. The frozen follow-up and other evaluation files are byte-identical.

### Expanded post-April training intake

Added **63 individually verified questions**, moving training from **253 to 316**. The additions use these crowd sources: infer 1, kalshi 22, manifold 6, metaculus 7, polymarket 27. The audit retains the upload identity, native historical quote and timestamp, operative rules, dated background, and terminal label for each question. Validation has 73 rows, test has 76, and the frozen epoch-2 follow-up has 40. Checks against the previous commit found byte-identical evaluation exports and disjoint event families for the additions.

The intake prioritized politics, technology, and markets across the uploaded ForecastBench files. It skipped sports and weather, multiple price thresholds for the same contract event in this batch, cross-venue equivalents, and overlaps with evaluation families. Examples include the November 3 WTI thresholds, which overlap a held-out observation, and forecasts about the California billionaire-tax initiative and German and Canadian elections, which are reserved for evaluation. The upload's technology-layoff threshold was 494,000 while the native operative rule used 447,000. The Manifold Rivian R2 title changed from June 15 in the upload to June 30 in the native record. Both discrepancies prevent admission. The September New Zealand rate question retains its published-decision versus settlement-date blocker. Unavailable historical quotes and insufficient dated background also prevented admissions. This intake remains below 400 verified training questions.

For RAND question 1707, July 1 in the CSV is the forecast close. The archive records July 20 as resolution. The Chinese National Bureau of Statistics published its result July 16 and its English release July 17. The model-facing probability is the archived June 11 daily aggregate. The upload value and both date fields are retained separately.

### November 25 shelved market retry

Reviewed three shelved questions spanning two underlying events. Native market metadata was accessible. Polymarket CLOB history returned HTTP 403 and the alternate trades endpoint returned HTTP 410. The Flight 12 launch deadline and redesignation rules differ. The splashdown venues differ on launch deadlines or the requirement for intact ocean contact. The Gabbard market counts a future departure announcement immediately and its window differs. The Kalshi lead opened after the cutoff. No row qualified. The unverified preview remains at 18 rows. The supplemental audit records source URLs and the cutoff-specific results.

### Expansion toward a larger original crowd-forecast cohort

Added two ForecastBench questions to training. RAND question 1717 has a July 9 daily crowd probability of 19.707816% and a Yes label. The dated NBS methodology establishes the measure. Reuters reported the qualifying NBS reading of 14.9% on July 20, and RAND records July 27 settlement. Metaculus question 43257 has a pre-cutoff community probability of 13.6% and a native No settlement. Its background uses the August 2019 Federal Register notice describing the volatility index. All source payloads used for these admissions are retained.

Training now has 318 questions toward the first target of 500. Validation has 73 toward 100. The frozen follow-up has 40 questions across 39 event families, against a fresh evaluation target of 200 questions and at least 150 families. Validation, the original test export and the frozen follow-up remain byte-identical. Screening the uploaded ForecastBench pool found 46 residual rows under the earlier title filter before these admissions. That inventory includes near-duplicates, overlaps with frozen families, outstanding chronology issues and unresolved evidence gaps. Reaching the targets requires substantially more independent candidate supply beyond the uploads.

After the event intake reaches the target, derive checkpoint dates across the forecasting window, from the first dated forecasting question or market opening to before the first decisive public signal. Retain earlier history as background. At each checkpoint require the latest eligible crowd observation and date-bound archived evidence. Save source hashes, quote times, forecast dates and any missing coverage. Preserve the single-cutoff files and keep all checkpoints from the same underlying event in the same split. Count distinct questions and event families separately from checkpoint rows.

### Recent external dataset screen

NeuPortal's CC BY 4.0 ledger has 82 distinct finalized Polymarket IDs after restricting to politics, technology, and markets, valid binary labels, and publisher records sealed after the call and before recorded resolution. Sampled 36 across these three categories. All 36 matched the native title, Yes/No settlement and publisher proof record for the market price and timestamp. Four already appear by native ID in the verified exports. The other 32 are contract matches and include complementary candidates and thresholds for shared races or price events. Benchmark matching does not establish uniqueness across venues, pre-outcome chronology, source proof timestamp verification or availability of dated background. The ledger's `our_p` is an AI prediction. Only `market_p_at_call` is a candidate crowd quote.

FutureWorldv2 has 2,067 resolved questions. Of 14 sampled Polymarket-backed binary rows from July or later, 13 had identifiable native market records and settlement values and all 13 native price-history requests returned HTTP 403. One market mapping was ambiguous. One of the 13 was a weather question and is out of scope. No exact native IDs joined the August or September SimpleFunctions feed. That feed's October partition was empty at the inspected revision. The feed's 24-hour quotes also require a separate timestamp and cutoff check.

All 32 sampled FutureWorldv2 Manifold contracts opened after the conservative start-of-day interpretation of the date-only benchmark cutoff. A separate end-of-day reconstruction recovered a timestamped quote for 27. These are leads at a later reconstructed cutoff. For each case, check the original rules and earliest public outcome, combine duplicate event families, and verify dated background before admission.

The current public FutureX Online snapshot has 75 rows and no binary outcome column. Pdata supplies cross-venue discovery and settlement records, with stated limits on its surviving pre-close prices. Vike offers day-level archival trades or quotes from July 25 onward, with full archive access requiring a key. It is a possible alternate source for Polymarket's blocked history. These sources were screened independently of the verified exports. No row was admitted in this pass.

### Five distinct FutureWorld event families

Added four training questions and one validation question from FutureWorldv2 and their exact Manifold contracts. The additions cover May U.S. manufacturing output, the June ECB rate decision, the Senate Banking CLARITY markup, the initial May U.S. payroll release, and NVIDIA's June Taipei Windows PC processor announcement. Each question has native trade history, exact venue rules, dated background, and a verified final label corroborated by a primary publication. The cutoff is independently reconstructed at the end of the benchmark reference day in UTC+8 and precedes the decisive public release. Existing test and epoch-2 follow-up files are byte-identical.

### Vike and NeuPortal historical trade cross-check

Checked six distinct NeuPortal candidates against exact native Polymarket condition IDs and Vike. The daily trade and top-of-book Parquet scans did not yield an eligible same-day observation for these contracts. Vike's market-specific trades endpoint returned an eligible pre-cutoff observation for all six. The candidate audit records the exact trade, transaction hash, timestamp, and source query. A trade of the No token is converted to a Yes probability by subtracting its price from one. This price type can differ from the ledger's sampled quote.

Admitted three new event families with timed quotes, dated source background, and native binary settlements. Apple's September 30 market-cap rank enters validation. The October SPY and spot gold price questions enter training. Three leads remain under review. The October NVIDIA rank contract needs clarification of the Saturday deadline and the applicable market close. The Silver and WTI thresholds need underlying-asset history to verify the first qualifying touch was after the cutoff. The original test and epoch-2 follow-up remain byte-identical.

### Fresh evaluation event families

Added two held-out event families, both linked by FutureWorldv2 to exact Manifold contracts. Apple WWDC's Google or Gemini mention resolved Yes and is corroborated by the June 8 Apple release. The May CISA catalog count resolved No. Its pinned May 13 official mirror contains four May-dated entries before the forecast. The final mirror snapshot before the June 7 backfill deadline contains 21, below 25. Both forecasts use the separately reconstructed end-of-day cutoff and native pre-cutoff trade observations.

The two rows extend the general test export and are available as a separate unscored cohort by IDs `manifold:sdpIcSuEhh` and `manifold:SLggQd2AEp`. All 76 prior test rows are preserved as an exact byte prefix, and the scored 40-question epoch-2 follow-up remains frozen. Counted cumulatively with its 39 distinct families, the new evaluation inventory contains 41 distinct families toward 150. Only the two additions are newly held out for an unscored comparison.

### Additional unscored evaluation family

Added `manifold:yQ565yCAc8`, the May U.S. core CPI monthly change question, to the general test export. FutureWorldv2 binds the question to the exact Manifold contract. The native pre-cutoff trade gives 36.0983% Yes. The initial June 10 BLS release reported a 0.2% core increase, supporting No. The prior April release supplies dated background. The frozen follow-up and existing train and validation rows remain byte-identical. The general test now has 79 questions, including three newly unscored families. Together with the 39 previously scored epoch-2 families, the tracked inventory is 42 families toward 150.

Kazakhstan's first Kurultai election is a separate candidate. The official result is available, but the Polymarket history endpoint returned HTTP 403 and Vike returned HTTP 401 on the market-specific request. The Manifold title search found no exact counterpart. The record remains outside the exports pending a dated crowd observation.

### MacBook Neo entry-price evaluation family

Added `manifold:nuLNPLQpnQ` from FutureWorldv2 to the general test export as a fourth unscored family. Its native post-trade probability was 28.0899% Yes at the separately reconstructed pre-outcome cutoff. Apple's March 4 release establishes the $599 launch price. June 25 reporting records the rise to $699, a qualifying price increase under the venue rules. The venue finalized Yes. The general test now contains 80 questions. Cumulative evaluation coverage is 43 families, comprising 39 previously scored epoch-2 families and four new unscored families. The frozen follow-up, training, and validation files remain byte-identical.

Pending candidates still include Waymo's service area, which requires a historical Robo Tracker total to verify the first qualifying crossing. The presidential impoundment question needs reconciliation of its saved quote and native rule text. The Russia–India–China question is assigned to a family already represented in training and cannot contribute a new evaluation family under the current grouping.

### Two further Metaculus evaluation families

Added Nigeria's headline inflation threshold (`metaculus:44553`) and the mainly AI-generated Billboard Hot 100 song question (`metaculus:40701`). Nigeria uses a 45% community estimate active at the October 1 cutoff, before the September inflation report. That report's 14.63% figure qualifies for Yes. The July and August readings in the dated background remain above 15%. The music question uses a 50% native estimate at the June 1 cutoff. The August reporting and native settlement support Yes. The later CSV observations were unsuitable for the reconstructed forecast chronology. The test export now contains 82 questions, including six new unscored families. With the 39 previously scored follow-up families, tracked coverage is 45 toward 150.

### Bank of Canada rate decision

Added the October 28 Bank of Canada policy decision as a new unscored evaluation family. The native Kalshi Yes bid/ask midpoint was 86.5% at the October 27 16:00 UTC candle close. The bank's September release records the earlier 2.25% policy target. Its October 28 release confirms a 25 basis point increase to 2.50%, matching the finalized Yes contract. This brings the general test to 83 questions and cumulative tracked evaluation coverage to 46 families, including seven new unscored families and 39 previously scored epoch-2 families.

Rechecked Metaculus 39886, the trilateral Russia–India–China meeting. The frozen 39.2% and the native end-of-day 36% disagree for April 30, so the question stays pending. Its fine print also needs to be retained if the quote is reconstructed and admitted.

### November central-bank evaluation questions

Added three distinct November decisions to the unscored evaluation cohort. The same method uses the latest eligible pre-cutoff hourly bid/ask midpoint, prior dated official commentary, the official decision, and the finalized native outcome. Sweden's Riksbank Yes baseline was 89.5%, the Bank of England's 99.0%, and the Reserve Bank of Australia's 92.0%. Each raised its policy rate by 25 basis points. The UK midpoint includes a 100% ask with a 98% bid. The three decisions are distinct underlying events and can still be economically correlated. The general test now has 86 questions. The tracked inventory has 49 of 150 families, including ten unscored additions and 39 previously scored epoch-2 families.
