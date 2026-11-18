# Issue resolution progress — 18 November 2026

The issues are **partly resolved**, not closed as a whole. This pass repaired the active research export, performed ten source-based outcome adjudications, recovered a dated numerical market proxy, and added substantive source reviews. It did not establish that 100 events are ready for model training.

| Item | Before this pass | Now |
|---|---:|---:|
| Retrieved pre-cutoff captures | 289 | 299 |
| Reviewed factual notes | 10 | 28, across 24 events |
| Reviewed opinion records | 32 | 37 |
| Events with reviewed expert arguments | 18 | 19 |
| Events with public/stakeholder arguments | 8 | 10 |
| Source-verified outcome labels | 0 finalized | 10 |
| Dated numerical market proxies | 0 | 1 |
| Original checkpoints excluded for timing or target ambiguity | 4 timing flags | 8 timing exclusions + 1 target exclusion |
| Approved training records | 0 | 0 |

## Repairs applied

**Timing exclusions are enforced.** LIRR, Hamm, Sabarimala, Pitchford, Carter, the Heathrow retrial, Hasakah and Junts are excluded at/after conservative documented-event-day boundaries. Pitchford now has a pre-checkpoint capture of the official opinion, resolving its previous provisional archival flag. Some other exclusions rely on dated official records or credible reporting for the audit; those live documents are not admitted as historical forecasting evidence. An unsafe checkpoint is excluded even when a confirming historical capture cannot be recovered.

The Heathrow verdict was reported May 14, so the existing May 15 reconstruction is also unsafe. Merely using the later May 18 archive capture as the exclusion boundary would incorrectly admit a post-verdict forecast. The new rule deliberately excludes the entire documented decisive day; it does not claim an exact first-disclosure hour.

**Target ambiguity is isolated.** The Marktredwitz question identifies the city but fixes docket 9 A 1.26. The official city judgment is 9 A 2.26; the operative 9 A 1.26 judgment concerns a farmer. Both were dismissed, but substituting the city case would silently change the target. All three checkpoints of this question are excluded pending an explicit corrected question/version.

The active research export is now `nonquarantined_research_checkpoints.jsonl`: **285 candidate checkpoints**, with no known timing/target exclusions. There are 91 non-excluded original reference checkpoints. These are not 91 verified training events; other gates still apply. The raw 100-question inventory and its audit trail are preserved.

**Ten labels were checked against the specified criteria and separate sources.** Seven court checks cover Cisco, Hamm, Pitchford, TPS/Mullin, Watson, Wolford and consolidated Rutherford/Carter. Three further checks use the Bank of Israel's official minutes, the Senate's complete French social-media-bill history, and Supreme Court Observer's Sabarimala account. All agree with provider labels. The formal judgment and substantive holding are distinguished; Pung remains outside this approved-label subset. Review is AI-assisted source adjudication, not a claim of independent human certification.

Outcome source bodies stay in ignored local caches. Label values and post-checkpoint texts are confined to DO_NOT_PROMPT artifacts. The forecast assembler reads only label-adjudication status and a criteria fingerprint; it never imports the outcome values or explanations.

**A numerical proxy was recovered without the blocked history API.** A May 3, 2026 12:23:02 UTC Wayback capture of the Bank of Israel market contains a displayed YES price of **0.53**, with bid/ask 0.50/0.56 and a separate last trade of 0.58. The exact market ID and archived-byte hash are verified. This observation enters only the May 9 and May 16 candidate checkpoints; it is unavailable at the May 2 checkpoint. At May 16 it is almost 13 days old, so it is not labeled current consensus.

It is a **near-target market proxy**, not published expert consensus. In particular, the no-decision/postponement fallback differs from BTF's July 1 fallback. Trader composition is unknown. No headline probability is invented from the event overview, and no settled current-market price is used as a historical forecast.

**Evidence coverage improved substantively.** New reviews include official oral-argument transcripts, competing statutory arguments, the procedural distinction between court communication and judgment, committee markup versus floor passage, second reading versus signature, and opposing voting-access positions. Exact publication/capture support and limitations are retained. A generic homepage or unrelated think-tank article is still not counted as an expert view.

**Browser-verification pages are rejected as source content.** The Bank of Israel HTML fetch returned a challenge despite HTTP 200. That body failed validation and was not admitted; official minutes provided the outcome check instead. The historical CLOB API's HTTP 403 was not repeatedly retried.

## Consensus requirement: two distinct uses

The intended first AI can synthesize a probability from qualitative, dated analyst arguments. Such an output must be labeled **AI-synthesized from human commentary**, not an observed human probability consensus. Therefore, absence of an explicitly published probability is not by itself a reason to abandon qualitative consensus-builder training.

However, a claim that the method beats a numerical human/crowd baseline requires actual comparable dated probabilities. Synthetic probabilities, policy preferences and market proxies with different settlement rules cannot silently substitute for that baseline. The exact-target numerical-human-consensus evaluation track remains unavailable for these selected questions. `DATA_READINESS_PROFILES.json` records this distinction; no evaluation protocol was silently changed and no model call was made.

## Still unresolved

- **90 outcome labels** have not received a completed source-based adjudication.
- **76 events** lack reviewed factual notes; **81** lack reviewed expert arguments; **90** lack reviewed public/stakeholder arguments. Available source captures alone do not close these gaps.
- Earlier checkpoints still need target/premise and unresolved-status checks, and the naive provider reference-clock interpretation remains documented rather than independently certified.
- The excluded original examples reduce the usable pool; replacement events need the same checks to reach 100 genuinely usable events.
- Qualified paired teacher forecasts, synthesized-consensus records and supported revisions have not been generated. The $5 Qwen budget remains unspent.

Training would currently amplify unverified labels and sparse narratives. The empty approved export is intentional. The corpus remains a research collection; do not describe the full set as accurate, leakage-free or training-ready.
