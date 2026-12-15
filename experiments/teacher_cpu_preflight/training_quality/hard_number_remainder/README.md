# Remainder hard-number research

This isolated branch starts at `d59b0c9`. Scope is the 568 training checkpoints with no integrated `hard_numbers` class at that commit. Frozen inputs and training outputs are never edited.

## Coverage reconciliation batch 0

`coverage_reconcile_batch0.jsonl` has one record per target checkpoint. At the start of this pass the target set contained 540 `timeline_only`, 25 `neither`, and 3 `dated_fallback` rows: 474 political and 94 nonpolitical. Cross-checking prior checkpoint-specific research found 111 raw hard-number records not integrated in the frozen preflight, 208 prior dispositions without integrated hard-number evidence, and 249 checkpoints with no prior research record (all political election questions).

Each record points to prior artifact paths and statuses, includes the canonical crowd timestamp when present, or the matching audited timestamp record when the checkpoint was appended after the canonical snapshot. The latter covers 94 checkpoints; all 568 timestamp records agree across their available sources. Prior facts/dispositions are candidates for re-review, not treated as integrated evidence. Strict inclusion still requires publication and availability before both crowd quote and checkpoint, plus relevance and prompt novelty.

## Batch 1: unsearched statewide-election baselines

`unsearched_state_baselines_batch1.jsonl` adds official 2024 presidential-elector party vote totals for 24 previously unsearched U.S. state-election events, replicated only to their eligible timeline-only checkpoints (116 records). The source is the U.S. House Clerk's 2024 election report; the prompt text was screened for the exact R/D/total/margin counts and none was already present. Every source publication/availability timestamp precedes both cutoffs. These figures are labeled as historical statewide partisan context, not candidate polling or primary support. `coverage_state_baselines_batch1.jsonl` provides one disposition per added checkpoint and marks each event as zero-integrated-HN at the `d59b0c9` baseline.

## Batch 2: prior nonpolitical source audit

`zero_event_prior_evidence_batch2.jsonl` adds 17 checkpoint-specific facts across five nonpolitical events that had no integrated hard-number checkpoint at `d59b0c9`: Fannie Mae IPO, Freddie Mac IPO, Discord IPO, Stripe IPO, and Kevin Warsh's Federal Reserve chair confirmation. Each source publication and availability timestamp precedes both cutoffs, and the fact is screened against the rendered timeline. `zero_event_prior_evidence_coverage_batch2.jsonl` records 30 dispositions: those 17 candidates, eight in-prompt duplicates (including the Jessie Buckley prior-nomination fact), and five rejections of the OpenAI ownership percentages because the page's publication date could not be verified and the group percentages do not establish Sam Altman's individual equity. The five events are newly covered at the event level; this batch does not change frozen inputs.

## Batch 3: Venezuela election audit context

`zero_event_political_prior_evidence_batch3.jsonl` adds the Carter Center's audited 2024 Venezuelan presidential-election result-form count and candidate totals to five checkpoints for the Machado physical-entry market. The report analyzed 24,532 polling-station result forms, 81.7% of stations; it reported 7,156,462 votes for Edmundo González and 3,241,461 for Nicolás Maduro from those forms. This is prior electoral context and does not measure travel or border entry. The report publication timestamp and the PDF's 2025-05-23 Last-Modified timestamp both precede every cutoff. The figures are absent from the frozen timelines. The companion coverage file records the five rows and their strict cutoff checks.

## Batch 4: prior primary results

`zero_event_political_primary_results_batch4.jsonl` adds pinned, pre-cutoff results from earlier same-party primaries for Mike Rogers (Michigan U.S. Senate, 2024), Shri Thanedar (MI-13, 2024), and Thomas Massie (KY-04, 2024), covering 15 checkpoints across three zero-integrated events. The historical vote totals and shares are not current polls and do not imply unchanged electorates. The source URLs pin Wikipedia revisions dated January–February 2025; each revision timestamp precedes both checkpoint cutoffs, and the exact values are absent from the rendered timelines. `zero_event_political_primary_results_coverage_batch4.jsonl` records the 15 row-level checks.

## Batch 5: prior statewide candidate results

`zero_event_political_prior_statewide_results_batch5.jsonl` adds historical statewide results for four candidates in zero-integrated gubernatorial-primary events: Amy Klobuchar's 2018 Minnesota DFL Senate primary, Jocelyn Benson's 2022 Michigan Secretary of State general election, Phil Weiser's 2022 Colorado Democratic attorney general primary, and Mandela Barnes's 2022 Wisconsin Democratic Senate primary (19 checkpoints). Each item states the previous office and election type and is framed as prior candidate support, not a current gubernatorial poll. The pinned revisions date from December 2024 through February 2025 and precede every cutoff; exact results were screened against all prompt timelines. The companion file records the per-checkpoint cutoff and novelty checks.

## Batch 6: prior district and Senate election results

`zero_event_political_prior_candidate_results_batch6.jsonl` adds prior election totals for four more zero-integrated events (18 checkpoints): Chris Coons's 2020 Delaware Democratic Senate primary, Steve Cohen's 2024 TN-09 Democratic primary, Jared Moskowitz's 2024 FL-23 general election, and Adriano Espaillat's 2024 NY-13 general election. It distinguishes primary results from prior general-election results and does not frame the latter as current primary polling. Each pinned article revision is from February 2025 and predates both cutoffs. Exact values were checked against the frozen timelines. `zero_event_political_prior_candidate_results_coverage_batch6.jsonl` records per-checkpoint cutoff and novelty dispositions.

## Batch 7: additional prior candidate results

`zero_event_political_prior_candidate_results_batch7.jsonl` adds historical election results for four further zero-integrated events (19 checkpoint records): Therese Terlaje's 2022 Guam Democratic legislative primary; Michael Blake's 2020 NY-15 Democratic primary; Antonio Reynoso's 2021 Brooklyn Democratic borough-president primary; and Elijah Manley's 2022 Florida House District 94 universal primary contest. Each item identifies the earlier office and contest and is framed as prior electoral support, not current polling. Pinned article revisions date from February 2025, before both relevant cutoffs. The facts were screened against each rendered timeline. `zero_event_political_prior_candidate_results_coverage_batch7.jsonl` records per-checkpoint checks.

## Batch 8: prior House district results

`zero_event_political_house_district_results_batch8.jsonl` adds official 2024 U.S. House candidate vote totals for four zero-integrated California district events (20 checkpoint records): CA-45, CA-48, CA-49, and CA-07. Exact candidate totals were screened against every rendered timeline; rounded 2024 shares or winner references may already appear there. The report identifies 2024 districts and is framed as historical context, not current polling or a claim that the electorate stayed unchanged. Publication is conservatively bounded to the end of the report's March 10, 2025 publication date in Washington time; the source PDF's March 19 ModDate supplies the later availability bound. Both precede the crowd quote and checkpoint timestamps. Companion coverage is in `zero_event_political_house_district_results_coverage_batch8.jsonl`.

## Batch 9: CA-04 prior House result

`zero_event_political_house_district_results_batch9.jsonl` adds the official 2024 CA-04 general-election totals (Mike Thompson, 227,730; John Munn, 114,950) to five checkpoints for a zero-integrated 2026 House race event. Exact candidate totals are absent from rendered timelines. The report's publication and PDF availability bounds precede every cutoff; the evidence is labeled as prior 2024 district context, not current polling or an unchanged-electorate claim. Per-checkpoint coverage is in `zero_event_political_house_district_results_coverage_batch9.jsonl`.

## Batch 10: prior House district results in five events

`zero_event_political_house_results_batch10.jsonl` adds official 2024 district vote totals to five zero-integrated events (24 checkpoint records): MO-05, two distinct MO-06 Republican-primary candidate markets, FL-06, and ME-02. These identify the prior district general-election context; the MO-06 and FL-06 facts do not measure primary candidates' support. ME-02 is explicitly first-choice ranked-choice voting data, with continuing/exhausted ballot counts retained in the source quote; it is not presented as a final round total. The report publication and PDF availability bounds precede all cutoffs. The companion coverage file records strict date and novelty checks.

## Batch 11: Arizona prior House seat count

`zero_event_political_arizona_house_baseline_batch11.jsonl` adds the official 2024 baseline for the 2026 Arizona House-seat count question (five checkpoint records): Democrats won three of nine districts, AZ-03, AZ-04, and AZ-07, while Republicans won the other six. The count is calculated from the report's candidate vote totals; the exact count and district list are absent from the prompt timelines. The source report and file availability bounds precede every cutoff. Companion coverage is in `zero_event_political_arizona_house_baseline_coverage_batch11.jsonl`.

## Batch 12: Benoît Payan prior sector result

`zero_event_political_marseille_payan_result_batch12.jsonl` adds official 2020 Marseille Sector 2 second-round results to five checkpoints for the Marseille mayor event: Payan's list received 4,452 votes (46.28% of expressed votes) and won 12 sector-council seats. This is explicitly sector-level list performance, not a direct citywide mayoral vote. Publication and availability are conservatively bounded to the end of June 29, 2020, in Paris time; the exact totals are absent from the prompt. Per-checkpoint coverage is in `zero_event_political_marseille_payan_result_coverage_batch12.jsonl`.

## Batch 13: Charles Booker prior primary result

`zero_event_political_charles_booker_prior_primary_batch13.jsonl` adds Charles Booker's 2022 Kentucky Democratic U.S. Senate primary result to five checkpoints for the endorsement event: 214,245 votes (73.29% of 292,310 reported votes). The pinned April 25, 2026 revision cites the Kentucky Secretary of State's official primary-results PDF; that PDF returned 403 from this environment, so the candidate totals were checked in the cited pinned revision. The revision timestamp precedes all cutoffs, and exact figures are absent from the timelines. The evidence is prior candidate support, not a current endorsement poll. Coverage is in `zero_event_political_charles_booker_prior_primary_coverage_batch13.jsonl`.

## Batch 14: Micah Lasher prior primary result

`zero_event_political_micah_lasher_primary_batch14.jsonl` adds the NYC Board of Elections certified 2024 Democratic primary for State Assembly District 69 to five checkpoints for the NY-12 nominee event: Micah Lasher received 7,410 of 14,081 reported votes, with Eli Northrup at 4,839. This is prior state-legislative primary support in Manhattan, explicitly distinguished from the congressional primary. The report says it was certified July 16, 2024; the source Last-Modified timestamp and conservative publication bound precede every cutoff. Exact totals are absent from the prompt. Coverage is in `zero_event_political_micah_lasher_primary_coverage_batch14.jsonl`.

## Batch 15: Chris Pappas prior general result

`zero_event_political_pappas_prior_general_batch15.jsonl` adds Chris Pappas's official 2024 NH-01 U.S. House result to five checkpoints for the New Hampshire Senate nomination event: 218,577 votes versus Russell Prescott's 185,936. This is prior district general-election support, not statewide Senate polling; the rendered prompt already contains more recent 2026 polls, while the exact vote totals are absent. Source publication and availability bounds precede every cutoff. Per-checkpoint coverage is in `zero_event_political_pappas_prior_general_coverage_batch15.jsonl`.

## Batch 16: Senate opening composition baseline

`zero_event_political_senate_composition_batch16.jsonl` adds the official Senate party division at the opening of the 119th Congress to five zero-integrated Senate control or seat-count events (23 checkpoint records): 53 Republicans, 45 Democrats, 2 Other, 0 vacancies, 100 total. The exact composition is absent from the rendered prompts. The evidence is a dated starting baseline, not a forecast of the 2026 result. Publication and availability are conservatively bounded to the end of the Congress-opening date, January 3, 2025, in Washington time. Per-checkpoint coverage is in `zero_event_political_senate_composition_coverage_batch16.jsonl`.

## Batch 17: preceding Russian Duma election baseline

`zero_event_political_russia_2021_baseline_batch17.jsonl` adds the preceding nationwide State Duma result to five checkpoints for the 2026 United Russia all-regions question: 28,064,200 federal-list votes (49.82%) and 324 of 450 seats in 2021. It is explicitly a national historical baseline and does not claim United Russia won every federal subject. The pinned May 11, 2026 revision cites the Central Election Commission's results; the archived CEC endpoint returned 503 in this environment, so the accessible pinned revision is documented as the verification source. Companion coverage is in `zero_event_political_russia_2021_baseline_coverage_batch17.jsonl`.

## Batch 18: Colombia presidential approval aggregate

`zero_event_political_colombia_petro_approval_batch18.jsonl` adds La Silla Vacía's January 2026 weighted approval estimate for Gustavo Petro (37% approval, 55% disapproval; five polls published mid-October through early January) to all five checkpoints for the Colombia presidential-tenure market. The article was published January 14, 2026 at 23:16:42 UTC, before all crowd observations and checkpoints. It is described as a multi-poll weighted estimate, not a single poll, and the exact percentages do not appear in the rendered timelines. The 37%/55% figures are relevant context for incumbent tenure; they do not directly measure a constitutional removal process. Per-checkpoint coverage is in `zero_event_political_colombia_petro_approval_coverage_batch18.jsonl`.

## Batch 19: Andy Biggs prior district result

`zero_event_political_andy_biggs_prior_result_batch19.jsonl` adds official 2024 Arizona-05 general-election totals to four checkpoints for Andy Biggs’s 2026 Arizona Republican gubernatorial-primary market: Biggs received 255,628 votes and Katrina Schaffner 167,680 (an 87,948-vote margin). The evidence is explicitly a prior congressional-district result under the 2024 boundaries, not a statewide primary poll or direct measure of current gubernatorial preference. Source publication and availability precede all quote and checkpoint timestamps, and the exact totals are absent from the rendered timelines. Per-checkpoint checks are in `zero_event_political_andy_biggs_prior_result_coverage_batch19.jsonl`.

## Batch 20: John Rose prior district result

`zero_event_political_john_rose_prior_result_batch20.jsonl` adds official 2024 Tennessee-06 general-election totals to five checkpoints for John Rose’s 2026 Tennessee Republican gubernatorial-primary market: Rose received 225,543 votes and Lore Bergman 106,144 (a 119,399-vote margin). This is clearly labeled as prior congressional-district support under 2024 boundaries, not a statewide primary poll. Both source dates precede every quote and checkpoint; exact totals are absent from the rendered timelines. Per-checkpoint checks are in `zero_event_political_john_rose_prior_result_coverage_batch20.jsonl`.

## Batch 21: California-49 exact prior result

`zero_event_political_ca49_exact_result_batch21.jsonl` adds official 2024 CA-49 House totals to five checkpoints for the question whether Republicans win the seat in 2026. Democrat Mike Levin received 197,397 votes to Republican Matt Gunderson’s 180,950, a 16,447-vote Levin margin. The prompt already gives Levin’s 52.2% share; the exact totals and margin are additional precision. This is a 2024 result under the district boundaries then in effect, not a 2026 preference poll. Source publication and availability precede the quote and checkpoint cutoffs. Per-checkpoint checks are in `zero_event_political_ca49_exact_result_coverage_batch21.jsonl`.

## Batch 22: California-45 exact prior result

`zero_event_political_ca45_exact_result_batch22.jsonl` adds official 2024 CA-45 totals to five checkpoints for the 2026 House seat question: Democrat Derek Tran received 158,264 votes and Republican Michelle Steel 157,611, a 653-vote Tran margin. The timeline already gives Tran’s 50.1% share, so the counts and exact margin add precision. This is explicitly a 2024 result under the boundaries then in force, not a current preference poll. Source publication and availability precede the quote and checkpoint cutoffs. Per-checkpoint checks are in `zero_event_political_ca45_exact_result_coverage_batch22.jsonl`.

## Batch 23: Senate opening composition

`zero_event_political_senate_opening_composition_batch23.jsonl` adds the official 119th Congress starting composition (53 Republicans, 45 Democrats, 2 Other, 0 vacancies; 100 seats) to eight checkpoints across two uncovered Senate-control/seat-count event markets. The Senate’s 119th Congress row supplies the dated January 3, 2025 snapshot; exact figures are absent from these rendered timelines. “Other” is retained as the source’s category. The facts establish the starting point only, with no inference about 2026 outcomes or caucusing. The publication/availability bound precedes all quotes and checkpoints. Per-checkpoint checks are in `zero_event_political_senate_opening_composition_coverage_batch23.jsonl`.

## Batch 24: Fannie Mae and Freddie Mac earnings

`zero_event_nonpolitical_gse_2025q3_earnings_batch24.jsonl` adds SEC-filed Q3 2025 earnings to eight checkpoints across the Fannie Mae and Freddie Mac IPO-timing markets. The quarterly reports show Fannie Mae net income of $3,859 million for Q3 and $10,837 million for the first nine months of 2025; Freddie Mac reported $2,773 million for Q3 and $7,954 million year to date. These are official operating-performance figures that provide financial context for a potential IPO; they do not establish a transaction schedule, recapitalization status, or capital availability. The filings and figures predate every quote and checkpoint, and the exact values are absent from the rendered timelines. Per-checkpoint checks are in `zero_event_nonpolitical_gse_2025q3_earnings_coverage_batch24.jsonl`.

## Batch 25: Stripe 2024 payment volume

`zero_event_nonpolitical_stripe_2024_volume_batch25.jsonl` adds Stripe’s primary-source 2024 annual-letter scale metrics to three IPO-timing checkpoints: $1.4 trillion total payment volume, up 38% year over year, equivalent to around 1.3% of global GDP as the letter describes it. The metric is processing volume rather than revenue or valuation, and it is not an IPO announcement. The letter is dated February 27, 2025; publication and availability are conservatively bounded to end-of-day Pacific time and precede all quote/checkpoint times. Exact values do not appear in the rendered timelines. Per-checkpoint checks are in `zero_event_nonpolitical_stripe_2024_volume_coverage_batch25.jsonl`.

## Batch 26: California-07 prior result

`zero_event_political_ca07_exact_result_batch26.jsonl` adds official 2024 CA-07 House totals to five checkpoints for Doris Matsui’s 2026 seat market: Matsui received 197,429 votes and Republican Tom Silva 98,341, a 99,088-vote margin. The prompt gives a Safe D rating but not exact prior vote counts. The comparison is explicitly under 2024 district boundaries, with no assumption of an unchanged electorate. Publication and availability predate all quote/checkpoint cutoffs. Per-checkpoint checks are in `zero_event_political_ca07_exact_result_coverage_batch26.jsonl`.

## Batch 27: 2019 Putin-Zelenskyy summit precedent

`zero_event_political_putin_zelensky_2019_meeting_batch27.jsonl` adds the December 9, 2019 face-to-face peace meeting between Putin and Zelenskyy to four checkpoints asking about future leader-level talks. A contemporary Atlantic Council article describes it as the first direct meeting between the presidents during peace talks and identifies the four Normandy summit leaders: Putin, Zelenskyy, Emmanuel Macron, and Angela Merkel. The fact is prior diplomatic precedent, not a prediction or claim about later meetings. The dated article precedes all quote/checkpoint cutoffs, and the 2019 meeting does not appear in the rendered timelines. Per-checkpoint checks are in `zero_event_political_putin_zelensky_2019_meeting_coverage_batch27.jsonl`.

## Batch 28: Treasury customs duties and refunds

`zero_event_political_treasury_customs_receipts_nov2025_batch28.jsonl` adds Treasury-reported November 2025 aggregate customs-duty receipts and refunds to the two timeline-empty checkpoints for the Supreme Court tariff-refund market. Table 4 reports $31.733 billion gross receipts, $977 million in refunds, and $30.756 billion net for November; FY 2026 through November totals are $64.824 billion gross, $2.714 billion refunded, and $62.109 billion net. These are aggregate customs-duty figures and do not isolate duties collected under the authority challenged in the case or determine refund eligibility. The original statement is dated December 10, 2025, preceding both quote/checkpoint cutoffs; the figures were cross-checked against Treasury’s API. Per-checkpoint checks are in `zero_event_political_treasury_customs_receipts_nov2025_coverage_batch28.jsonl`.

## Batch 29: DeepSeek V3.2 training scale

`zero_event_nonpolitical_deepseek_v32_training_scale_batch29.jsonl` adds the official December 1, 2025 DeepSeek V3.2 release announcement’s agent-training data scale to the two timeline-empty V4 release checkpoints: more than 1,800 environments and more than 85,000 complex instructions; V3.2 was also listed as live on the App, Web, and API. This describes predecessor-model development and availability only; it does not imply a V4 release schedule. The date-only publication bound uses end of day China Standard Time and precedes both crowd/checkpoint cutoffs. Per-checkpoint checks are in `zero_event_nonpolitical_deepseek_v32_training_scale_coverage_batch29.jsonl`.

## Batch 30: KIIS December 2025 peace-plan survey

`zero_event_political_ukraine_kiis_dec2025_survey_batch30.jsonl` adds a KIIS primary-source survey to four Ukraine-ceasefire-framework checkpoints. In its final December 2025 results, KIIS reported 69% of 1,001 surveyed adults ready to approve a hypothetical peace plan with security guarantees; 74% rejected a distinct plan lacking specific security guarantees. The poll’s fieldwork ran Nov. 26–Dec. 29, 2025, and the final result release was dated Jan. 2, 2026, before all quotes/checkpoints. These are hypothetical public-opinion responses, not an official Ukrainian acceptance or a measure of the contract’s exact U.S.-backed proposal. The visible UN vote remains separate diplomatic context. Per-checkpoint checks are in `zero_event_political_ukraine_kiis_dec2025_survey_coverage_batch30.jsonl`.

## Batch 31: Florida constitutional amendment threshold

`zero_event_political_florida_amendment_60pct_threshold_batch31.jsonl` adds Florida Constitution Article XI, Section 5(e), which requires at least 60% of electors voting on a proposed amendment to approve it. The denominator is ballots cast on the measure, not registered voters. This is the legal threshold relevant to Amendment 3 passage, not a poll or estimated vote share. The official Florida Senate Constitution page is preserved in a Wayback capture from November 14, 2017, well before all quote/checkpoint dates; the timeline contains Florida electoral history but not this threshold. Per-checkpoint checks are in `zero_event_political_florida_amendment_60pct_threshold_coverage_batch31.jsonl`.

## Batch 32: Marie Gluesenkamp Perez’s 2024 WA-03 primary

`zero_event_political_wa03_perez_2024_primary_batch32.jsonl` adds the Washington Secretary of State’s official 2024 WA-03 top-two primary results to four checkpoints asking whether Marie Gluesenkamp Perez advances in the 2026 primary. Perez received 97,274 votes (45.86%) to Joe Kent’s 83,389 (39.31%), finishing first among four candidates; total votes were 212,123. The page was last updated August 20, 2024 at 5:17 PM Pacific, before all quotes/checkpoints. This is explicitly a prior primary result under 2024 district boundaries, not a current poll or a claim about unchanged electorates. Per-checkpoint checks are in `zero_event_political_wa03_perez_2024_primary_coverage_batch32.jsonl`.

## Batch 33: Senate Class II potential incumbent pool

`zero_event_political_senate_class_ii_pool_apr2026_batch33.jsonl` adds the April 1, 2026 archived U.S. Senate Class II roster to four checkpoints for the question whether exactly one Democratic senator loses a 2026 primary. Of 33 Class II senators whose terms expire in 2027, 13 were Democrats and 20 Republicans in the roster. This is an upper bound on the Democratic incumbent pool, not a count of those planning to run; retirements and eligibility criteria reduce it. The exact counts are absent from the prompt timeline, which gives Delaware partisan history. Per-checkpoint checks are in `zero_event_political_senate_class_ii_pool_apr2026_coverage_batch33.jsonl`.

## Batch 34: Bank of Canada March policy rates

`zero_event_nonpolitical_boc_march2026_rates_batch34.jsonl` adds the Bank of Canada’s March 18, 2026 policy-rate levels to the two reconciliation-ledger checkpoints for the June 10 rate-decision event. The Bank held the overnight target at 2.25%, with the Bank Rate at 2.50% and deposit rate at 2.20%. This is the official rate configuration entering the June decision, not a forecast. The release page is dated March 18; the conservative end-of-day Eastern Time bound precedes the May quote/checkpoint cutoffs. The ledger lists no visible timeline entries for these rows. Per-checkpoint checks are in `zero_event_nonpolitical_boc_march2026_rates_coverage_batch34.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 35: prior Trump attendance at NATO summit meetings

`zero_event_political_trump_prior_nato_attendance_batch35.jsonl` adds two directly documented prior leader-level summit appearances (Brussels in 2017; London leaders meeting in 2019) and a separate 2018 pre-summit meeting to five checkpoints asking whether Trump will attend the 2026 Ankara Summit. The source set consists of three date-specific contemporaneous NATO transcripts; the 2017 page records Trump dedicating the Article 5 memorial, the 2018 page identifies a Stoltenberg meeting with Trump ahead of the Brussels Summit (not counted as summit attendance), and the 2019 page identifies him as a speaker at the London leaders meeting. These are historical precedents only, with no inference about 2026. All publication/availability bounds precede the April–June 2026 cutoffs. Per-checkpoint checks are in `zero_event_political_trump_prior_nato_attendance_coverage_batch35.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 36: Timothée Chalamet prior lead-actor nominations

zero_event_nonpolitical_chalamet_prior_best_actor_nominations_batch36.jsonl adds the Academy’s count of two prior Actor in a Leading Role nominations—Call Me by Your Name at the 90th ceremony and A Complete Unknown at the 97th—to three checkpoints for the 98th Best Actor award. Both source pages are pinned Wayback captures of the Academy’s official ceremony pages from January 23, 2018 and January 23, 2025. The nomination history is prior category context, not a claim about the 98th ceremony outcome. Conservative publication bounds and exact archived availability precede all quote/checkpoint cutoffs. Per-checkpoint checks are in zero_event_nonpolitical_chalamet_prior_best_actor_nominations_coverage_batch36.jsonl. This is one newly covered zero-integrated-HN event key.

## Batch 37: Sam Altman’s 2023 equity statement

zero_event_nonpolitical_altman_2023_equity_statement_batch37.jsonl adds Altman’s direct May 16, 2023 hearing statement that he had no equity in OpenAI to five timeline-empty checkpoints. The source is a dated transcript of the Senate Judiciary Subcommittee hearing; the official Senate committee page confirms the hearing date and lists Samuel Altman as a witness. The statement is individual-level historical context only and does not establish his 2026 ownership status. Publication/availability precede all quote/checkpoint cutoffs. Per-checkpoint checks are in zero_event_nonpolitical_altman_2023_equity_statement_coverage_batch37.jsonl. This is one newly covered zero-integrated-HN event key.

## Batch 38: Trump Mobile’s original T1 price and schedule

zero_event_nonpolitical_trump_mobile_2025_price_schedule_batch38.jsonl adds the official Trump Mobile T1 page’s advertised $499 price, $100 down payment, and September 2025 availability target to two checkpoints for a June 2026 phone-release question. The figures come from June 18, 2025 Wayback captures of the company’s own product and home pages. They document the original marketing plan only, not delivery or a current schedule. Both captures predate the crowd quotes and checkpoints. Per-checkpoint checks are in zero_event_nonpolitical_trump_mobile_2025_price_schedule_coverage_batch38.jsonl. This is one newly covered zero-integrated-HN event key.

## Batch 39: Xavier Becerra’s prior statewide result

zero_event_political_becerra_2018_attorney_general_result_batch39.jsonl adds Becerra’s 2018 California Attorney General general-election totals to five checkpoints for the 2026 gubernatorial-election market. The official California Secretary of State Statement of Vote reports 7,790,743 votes (63.6%) for Becerra and 4,465,587 (36.4%) for Steven C. Bailey; the 3,325,156-vote margin is calculated from those totals. The exact official PDF is pinned to its first archived capture on April 25, 2019. These are prior results in a different statewide office, not current governor polling or a prediction. Per-checkpoint timeline and cutoff checks are in zero_event_political_becerra_2018_attorney_general_result_coverage_batch39.jsonl. This is one newly covered zero-integrated-HN event key.

## Batch 40: prior Veo announcement interval

`zero_event_nonpolitical_veo_prior_announcement_interval_batch40.jsonl` records Google’s prior Veo generation announcements for three timeline-empty Veo 4 release checkpoints. Google’s official Flow/Veo post identifies Veo 3 on May 20, 2025; a later official post introduces Veo 3.1 on October 15, 2025, an interval of 148 calendar days. This records two earlier version announcements only, not a guaranteed cadence or any claim about Veo 4 timing. The `datePublished` timestamps on both original Google Blog articles precede every associated crowd quote and checkpoint. Per-checkpoint duplicate and cutoff checks are in `zero_event_nonpolitical_veo_prior_announcement_interval_coverage_batch40.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 41: prior Meta Movie Gen research specifications

`zero_event_nonpolitical_meta_moviegen_prior_specs_batch41.jsonl` adds a dated technical baseline to five timeline-empty checkpoints for the Meta “Mango” release question. Meta AI’s October 4, 2024 research announcement described Movie Gen as a 30-billion-parameter transformer producing videos up to 16 seconds at 16 frames per second. The article date is conservatively bounded at end-of-day Pacific time converted to UTC, before every quote and checkpoint. This is explicitly a prior research system’s specification, not a Mango specification or evidence of Mango availability. Per-checkpoint cutoff/novelty checks are in `zero_event_nonpolitical_meta_moviegen_prior_specs_coverage_batch41.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 42: Robinhood Prediction Markets Hub volume

`zero_event_nonpolitical_robinhood_contract_volume_batch42.jsonl` adds Robinhood’s disclosed Q3 and October 2025 event-contract volumes to five timeline-empty checkpoints for the proposed MIAXdx prediction-market launch. The company reported 2.3 billion contracts in Q3 2025 (more than double sequentially) and 2.5 billion in October. The release was published November 5, 2025 at 21:05:28 UTC, before all quotes/checkpoints. These are overall Robinhood Prediction Markets Hub totals, not MIAXdx-specific volume or a launch-date indicator. Per-checkpoint checks are in `zero_event_nonpolitical_robinhood_contract_volume_coverage_batch42.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 43: prior DeepSeek model-release interval

`zero_event_nonpolitical_deepseek_prior_release_interval_batch43.jsonl` adds two dated prior DeepSeek model-page releases to the timeline-empty V4 checkpoints. Archived official Hugging Face pages record DeepSeek-V3.1’s public repository creation on August 21, 2025 and V3.2’s on December 1, 2025, 102 calendar days apart. The date-pinned snapshots were available before every quote/checkpoint. This is a two-release historical interval, not a cadence promise or a V4 date claim. Per-checkpoint checks are in `zero_event_nonpolitical_deepseek_prior_release_interval_coverage_batch43.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 44: John McGuire’s prior VA-05 result

`zero_event_political_mcg_vA05_prior_result_batch44.jsonl` adds John McGuire’s 2024 VA-05 general-election result to five checkpoints on his 2026 House race. The official Clerk report records 249,564 votes for McGuire, 184,229 for Gloria Tinsley Witt, and 2,046 write-ins; the 65,335-vote McGuire–Witt margin is calculated. The data are explicitly labeled under 2024 district boundaries and make no assumption that the 2026 electorate or map is unchanged. The report’s March 10, 2025 publication date and March 19 first archived availability both predate every quote/checkpoint. The current timeline contains ratings/fundraising and a Tom Perriello profile, but not these totals. Checks are in `zero_event_political_mcg_vA05_prior_result_coverage_batch44.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 45: Chris Coons’s prior Senate result

`zero_event_political_coons_prior_senate_result_batch45.jsonl` adds Coons’s prior Delaware U.S. Senate general-election totals to four checkpoints for the 2026 Democratic nomination. The official Clerk report lists Coons at 291,804 votes, Lauren Witzke at 186,054, Mark Turley at 7,833, and Nadine Frost at 5,244; the Coons–Witzke margin is calculated as 105,750. The report’s February 26, 2021 publication and first archived availability June 15, 2024 predate every quote/checkpoint. This is historical general-election context, not a 2026 primary poll or result. The timeline contains statewide party history and 2026 fundraising but not these totals. Per-checkpoint checks are in `zero_event_political_coons_prior_senate_result_coverage_batch45.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 46: Shri Thanedar’s prior MI-13 result

`zero_event_political_thanedar_prior_mi13_result_batch46.jsonl` adds Thanedar’s 2024 general-election result to four timeline-bearing checkpoints for his 2026 Democratic nomination. The official Clerk report records 220,788 votes for Thanedar, 78,917 for Martell Bivings, 13,367 for Simone Coleman, 5,726 for Chris Clark, and 2,825 for Chris Dardzinski; his 141,871-vote margin over the next-highest candidate is calculated. These are historical totals under 2024 district boundaries, not 2026 polling or an assumption that electorate boundaries are unchanged. The March 10, 2025 report publication and March 19 archive availability precede all quotes/checkpoints. The existing timeline shows a 2026 general rating and a Republican primary poll, not these totals. Per-checkpoint checks are in `zero_event_political_thanedar_prior_mi13_result_coverage_batch46.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 47: Thomas Massie’s prior KY-04 result

`zero_event_political_massie_prior_ky04_result_batch47.jsonl` adds Massie’s 2024 KY-04 general-election totals to four timeline-bearing checkpoints for his 2026 Republican nomination. The official Clerk report gives 278,386 votes for Massie and 1,131 for write-in Benjamin August Middendorf. The values are explicitly tied to 2024 district boundaries, not used as current primary polling or a map-stability claim. The report’s March 10, 2025 publication and March 19 archived availability predate every quote/checkpoint. The timeline covers his 2025 legislative actions but omits these totals. Per-checkpoint checks are in `zero_event_political_massie_prior_ky04_result_coverage_batch47.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 48: Mike Rogers’s prior Senate result

`zero_event_political_rogers_prior_senate_result_batch48.jsonl` adds Rogers’s 2024 Michigan U.S. Senate general-election totals to five checkpoints for his 2026 Republican primary. The official Clerk report lists 2,693,680 votes for Rogers and 2,712,686 for Elissa Slotkin, a 19,006-vote Slotkin margin. The report was published March 10, 2025 and available in the archive by March 19, before every quote/checkpoint. These are prior general-election results, not 2026 primary polling. The current timeline includes 2026 general-election polls but not the 2024 vote totals. Per-checkpoint checks are in `zero_event_political_rogers_prior_senate_result_coverage_batch48.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 49: Jared Moskowitz’s prior FL-23 result

`zero_event_political_moskowitz_prior_fl23_result_batch49.jsonl` adds Moskowitz’s 2024 FL-23 general-election result to four checkpoints for his 2026 Democratic nomination. The official Clerk report lists 196,311 votes for Moskowitz and 178,006 for Republican Joseph “Joe” Kaufman, an 18,305-vote margin. The results are labeled under 2024 district boundaries and are not primary polling. The report’s March 10, 2025 publication and first archived availability on March 19, 2025 predate every quote/checkpoint. The current timeline contains 2025 candidate declarations but not the prior totals. Checks are in `zero_event_political_moskowitz_prior_fl23_result_coverage_batch49.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 50: Steve Cohen’s prior TN-09 result

`zero_event_political_cohen_prior_tn09_result_batch50.jsonl` adds Cohen’s 2024 TN-09 general-election totals to five checkpoints for the 2026 Democratic nomination. The official Clerk report lists Cohen at 159,522 votes, Charlotte Bergmann at 57,411, Wendell Wells at 3,708, and Dennis Clark at 3,062; Cohen’s 102,111-vote margin over Bergmann is calculated. Results are labeled for 2024 district boundaries and are not primary polling. The official report’s March 10, 2025 publication and March 19 archived availability predate every quote/checkpoint. The timeline’s newer 2026 primary poll does not include these prior results. Per-checkpoint checks are in `zero_event_political_cohen_prior_tn09_result_coverage_batch50.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 51: Antonio Reynoso’s prior Kings Borough President result

`zero_event_political_reynoso_prior_kings_bp_result_batch51.jsonl` adds Reynoso’s 2021 Kings County Borough President general-election totals to the three checkpoints for his 2026 NY-07 Democratic nomination. The official NYC Board of Elections certified report lists 235,118 Democratic-line votes for Reynoso; Menachem Raitport received 66,490 Republican-line and 7,578 Conservative-line votes (74,068 combined), for a calculated Reynoso margin of 161,050. This is a prior local-office result, not a 2026 congressional primary poll. The certified report and its archived availability in December 2021 predate every quote/checkpoint. The timeline contains other candidate declarations/polling but not Reynoso’s prior totals. Per-checkpoint checks are in `zero_event_political_reynoso_prior_kings_bp_result_coverage_batch51.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 52: Ashley Moody’s prior Florida statewide result

`zero_event_political_moody_prior_fl_ag_result_batch52.jsonl` adds Moody’s 2022 Florida Attorney General general-election result to five 2026 Senate-primary checkpoints. The Florida Division of Elections official results list Moody at 4,651,279 votes (60.6%) and Aramis Ayala at 3,025,943 (39.4%), a calculated margin of 1,625,336. This is a prior race for a different statewide office, not Senate-primary polling. The official historical results index was archived on December 20, 2022; a conservative end-of-day Eastern publication bound and availability both precede every quote/checkpoint. Existing timeline entries show 2026 general-election polls but not this prior Attorney General result. Per-checkpoint checks are in `zero_event_political_moody_prior_fl_ag_result_coverage_batch52.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 53: Byron Donalds’s prior FL-19 result

`zero_event_political_donalds_prior_fl19_result_batch53.jsonl` adds Donalds’s 2024 FL-19 general-election result to five checkpoints for the 2026 Florida Republican gubernatorial primary. The official Clerk report lists 275,708 votes for Donalds and 140,038 for Kari L. Lerner, a calculated 135,670-vote margin. This is prior congressional electoral history, not a 2026 gubernatorial-primary poll; it is explicitly labeled under 2024 district boundaries. The March 10, 2025 report publication and March 19 archived availability predate all quotes/checkpoints. The prompt’s polls/debate do not contain these totals. Checks are in `zero_event_political_donalds_prior_fl19_result_coverage_batch53.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 54: Lisa Demuth’s prior MN-13A result

`zero_event_political_demuth_prior_mn13a_result_batch54.jsonl` adds Demuth’s 2024 Minnesota House District 13A general-election totals to five 2026 gubernatorial-primary checkpoints. The official Minnesota Secretary of State reports 19,215 votes (75.30%) for Demuth, 6,282 (24.62%) for Cindy Aho, and 20 write-ins (0.08%). These are prior state House results under the 2024 map, not gubernatorial-primary polling. The state results portal was archived November 26, 2024, with end-of-day Central as the conservative publication bound; both publication and availability precede every quote/checkpoint. The current timeline includes polls/caucus/rating data but not these totals. Checks are in `zero_event_political_demuth_prior_mn13a_result_coverage_batch54.jsonl`. This is one newly covered zero-integrated-HN event key.

## Batch 55: Amy Klobuchar’s 2024 Minnesota Senate result

`zero_event_political_klobuchar_2024_senate_result_batch55.jsonl` adds the official 2024 Minnesota U.S. Senate general-election totals to five checkpoints for Klobuchar’s 2026 Minnesota gubernatorial primary. The Clerk’s report lists 1,792,441 votes for Klobuchar and 1,291,712 for Royce White, with 55,215 for Rebecca Whiting, 46,377 for Joyce Lynne Lacey, and 3,578 write-ins. The 500,729-vote margin and percentages are calculated from those totals. This is a previous statewide result in a different office, not a gubernatorial-primary poll. The PDF says it was published March 10, 2025; its March 19 PDF modification timestamp is recorded as availability. Both precede all five crowd quotes and checkpoints. The 2024 totals do not appear in the rendered input timelines. Per-checkpoint checks are in `zero_event_political_klobuchar_2024_senate_result_coverage_batch55.jsonl`.

## All training IDs at batch 55

Run `python reconcile.py /path/to/c71f235/training_data/multi_checkpoint_v1/full/checkpoints.jsonl` with Python 3.11+. The expanded canonical file comes from c71f2357ad7a64c907a6acd42aecec8f83bb66ed. Frozen class is read directly from training_quality/train.jsonl.gz. The ledger joins the preflight research JSONL batches including event-to-checkpoint assignments, family_mix evidence and input records, rendered publisher additions and batches 0–55. References use paths relative to experiments, one-based lines and zero-based evidence or publisher indexes. Legacy embedded measures remain represented by frozen class. Publication-only records are references only.

Of 2,071 training IDs across 428 events, 1,503 already have integrated numbers. Another 397 have at least one raw hard-number candidate dated strictly before both timestamps, including 350 with batches 1–55. Candidate means timing only and includes duplicates, previously withheld items and calculated values. No automatic acceptance. There are 171 gaps in 43 events, 18 of which have coverage elsewhere. Event counts never substitute for ID matches. Twenty-one quotes coincide with checkpoint time, so the same strict bound applies twice. Reopen all 218 IDs without integrated numbers or a batches 1–55 candidate, including 47 legacy-only candidates.

## Batch 56

106 direct context candidates across 28 House events. Run `python search.py /path/to/2024election.pdf` with the cited House Clerk PDF and Poppler. The cover publication date (end of March 10 Eastern) and PDF modification time (March 19 UTC, used as an availability proxy as in batch 55) precede both cutoffs. No aggregate appears verbatim in the corresponding prompt after comma normalization. Statewide totals for 101 district questions avoid claims about redrawn boundaries. National votes for five majority questions do not imply seat allocations. Treat as coarse prior context only, subject to review.

## Batch 57

Eight historical container traffic mix candidates (UNCTAD publication listing dated February 22, 2024) and five separate benchmark candidates (Anthropic announcement dated February 5, 2026). Both public dates are bounded at noon UTC the following day to handle unknown publication times anywhere on Earth. Availability uses these public release dates, without independent archival captures. Neither source measures the contract's current value. The benchmark is vendor-reported and should be withheld if only Arena scores are desired. The search script reconstructs these rows from manual transcriptions and checks the cutoffs and quoted numbers against the prompts.

## Batch 58 and post-search index

Rebuild batches 56–58 with `python search.py /path/to/2024election.pdf /path/to/c71f235/training_data/multi_checkpoint_v1/full/timelines.jsonl` after running reconcile.py. The search scans same-event archive entries published strictly before both bounds for the 99 remaining checkpoints, using the listed case-insensitive regex and at least one digit. It compares against the exact rendered prompt and logs all outside-prompt matching entry IDs. 74 had no such matches and 25 had matches screened out after review. This is an archive search, not exhaustive web coverage. Preserve prior withholds including Bolojan's resolution boundary.

Of these 99, 22 have separate derived features, never new direct evidence. Poll differences use one visible named Republican primary survey per checkpoint (most recently archived qualifying row, not necessarily most recent fieldwork). Elapsed UTC calendar days are measured to the quote date, without assuming continued service or a pending case. The 77 others have no proposed additions from this search.

Join post_search.jsonl to reconciliation.jsonl by checkpoint_id for all 2,071 training IDs. 1,503 integrated, 350 prior batches 1–55 candidates, 119 additional direct context candidates and 99 without a fresh direct candidate. Candidate totals are research leads, not a revised coverage claim. No frozen inputs, labels, model outputs or split assignments changed.
