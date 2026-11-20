# External resolution and evidence check — candidate bc22ea66 (2026-11-20)

**Event:** `btf3:bc22ea66-ffbb-5ada-b4f3-bcb1d807a21a`. **Disposition: HOLD — exact question/settlement and checkpoint provenance not verified.** This is a research memo, not an approved label or model input.

## Evidence located in tracked repository

- `reviewed_opinion_specs.json` includes a reviewed expert argument attributed to Sara Wyant, archived May 8, 2026 at 12:15:33 (timestamp string `20260508121533`), SHA256 `b32e094b4d4e1d18796fca6e103197930b144a6e5c8f9db4f8d53cd08e46a92c`. Original article: https://hpj.com/2026/05/08/with-house-farm-bill-passage-whats-the-outlook-in-the-senate/ . Argument: bipartisan Senate hurdles and disputes over SNAP and other policy. No numeric forecast. **Original archived payload bytes were not independently rehashed in this check.**
- The deferred queue lists only `full_duration_coverage_not_certified`, but there is no matching record in the inspected `readiness_reviews_DO_NOT_PROMPT.json` or `focused_label_adjudications_DO_NOT_PROMPT.json`.
- The exact event question, target bill, cutoff date and settlement criteria remain unavailable in the inspected repository files. A farm-bill topic match does not establish that the target is enactment, Senate passage, committee action, or passage by a particular deadline.

## Independently located external legislative records (NOT automatically model inputs)

1. Congressional Research Service, *Farm Bills: Major Legislative Actions, 1965–2026*, updated September 23, 2026: https://www.everycrsreport.com/reports/R45210.html . Records H.R. 7567 passing the House on April 30 and the Senate committee reporting its farm bill September 16; its table shows **no Senate floor passage, conference approval or public law** as of that report.
2. Congressional Research Service, *Farm Bill Primer: Overview and Status*, November 6, 2026: https://www.everycrsreport.com/files/2026-11-06_IF12047_82e0ebf2e3cbe31ec16cd4c5556e9737d78f5a01.html . Confirms the distinct House-passed H.R. 7567 and Senate committee-reported S. 5526, not final enactment.
3. Congressional Research Service, *The 2026 Farm Bill: Comparison of the House-Passed and Senate Committee-Reported Bills with Current Law*, November 10, 2026: https://www.everycrsreport.com/files/2026-11-10_R48918_dbf6dbf844f56c290c9ca1d3c7c680c04a818ddb.html . House passage April 30, Senate committee report September 16. Distinguishes the two bills and their substantive differences.
4. U.S. House Agriculture Committee, September 16, 2026 statement: https://agriculture.house.gov/news/documentsingle.aspx?DocumentID=8274 . Confirms committee advancement and describes full five-year enactment as a future objective. This is a partisan stakeholder statement, not neutral probability evidence.
5. Reuters, November 19, 2026, *Trump pressures Congress to pass farm bill this year*: https://www.reuters.com/world/us/trump-urges-congress-pass-new-farm-bill-2026-11-19/ . Reports the bill still needs Senate passage. **Post-cutoff information must never be used in earlier forecasting inputs.**

## What can and cannot be concluded

- **Supported:** House passed a farm bill April 30; Senate committee advanced a distinct version September 16; full enactment was still pending in the November 2026 reports.
- **NOT supported:** a binary label for this BTF-3 event. If the target were House passage by April 30, the answer would differ from a target of full enactment by November 20, and both differ from Senate committee approval. Exact criteria and deadline are essential.
- **NOT verified:** exact forecast opening, original question bytes/hash, authoritative settlement, archive body hash, time-safe historical source availability at >=3 checkpoints, complete timeline narrative, competing stakeholder argument coverage.

## Next verification steps

1. Retrieve the event's original question and settlement record from the BTF-3 source inventory, including question ID, original resolution criteria, end date and reference timestamps.
2. Compare the criterion with legislative status from the appropriate **as-of-deadline** official Congressional record; independently adjudicate label and record exact citation and passage.
3. Retrieve raw checkpoint packets and archive payloads for this event; verify capture timestamps and SHA256, review every selected checkpoint's facts and attributed arguments.
4. Run the existing scope, duration, cutoff, label and release audits. Do not change readiness flags until all gates pass.

**No new approved events or teacher calls in this check.**
