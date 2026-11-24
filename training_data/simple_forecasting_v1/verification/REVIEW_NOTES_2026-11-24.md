# Pending-event review — 24 November 2026 (audit notes only; exports NOT changed)

Environment limits: the shell could not reach Wikipedia, Wayback, platform APIs or metaculus.com (all connections refused, including with the supplied Metaculus token), so no source bytes could be acquired or hash-checked. Evidence below comes from search/fetch summaries only. No export, split, STATUS or epoch-2 file was modified. Totals remain 336 verified / 25 pending / 12 excluded; epoch-2 follow-up stays at 8.

## Proposed VERIFIED (label supported; admission still needs pre-cutoff background bytes + validation)
- polymarket:0xa2e4... (R below 190 House seats): label 1. AP called House for Democrats Nov 4 (Spectrum/AP); NPR/WFAE Nov 19, updated Nov 22: Democrats 47 flips, projected 260, two uncalled D-leading races, so R <= ~177. Rule differences cannot change a 177-vs-190 result. Overlaps frozen midterms family: not epoch-2 eligible.
- polymarket:0x307a... (D control Senate): label 1. AP: Democrats flipped seven Senate seats by Nov 4; majority far above 50 so VP/fallback rule moot. Not epoch-2 eligible.
- polymarket:0x16c6... (D Senate + D House): label 1, same evidence. Shares underlying events with frozen midterms data despite different family ID: not epoch-2 eligible.
- manifold:uISNlAqC2E (R House majority): label 0. Same House evidence; Clerk's official page not yet updated, but R cannot reach 218. Not epoch-2 eligible.
- kalshi:KXISRAELKNESSET-26-BEN (Bennett 2026): label 0. Election Oct 27, 2026; Likud 27 seats, Yashar 21, Together (Bennett-led) 12 (Wikipedia citing Central Elections Committee; Israel National News Oct 28-29). No against any mapping of "Bennett 2026". Frozen record has no background (event_details null); needs pinned pre-cutoff background (Together list formed April 2026).

## PENDING — what would resolve
- metaculus:38783 Musk denaturalization: Metaculus record/CP history at 2026-05-28 (stored 0.001 vs cached page 3%); source covering whole window showing no filing; search-engine title differs from stored text.
- metaculus:37523 Houthi truce: a Sept 30, 2025 albawaba piece says Houthis announced ending the truce (would make window events pre-cutoff); need credible reports on direct US-Houthi attacks 2025-05-06..2026-06-01. CNBC Aug 12, 2026 headline: first Red Sea death since Iran war began.
- metaculus:38166 impoundment: depends on Metaculus assessment; Sept 2025 AVAC order was emergency-docket, not merits; need Metaculus resolution.
- metaculus:39142 same-sex marriage cert: Davis v. Ermold denied Nov 10, 2025 (SCOTUSblog); need orders lists/SCOTUS source confirming no grant before 2026-07-01.
- metaculus:39886 RIC trilateral: no dated source found for Jun-Aug 2026 (an Indiablooms "2026" hit was a 2020 meeting).
- metaculus:42559 conventions: RI Comic Con held Nov 2026 (NBC10, Nov 14, no measles mention); need post-event coverage for RI Anime Con (Jun 6-7) and Fan Expo Boston (Aug 7-9).
- metaculus:43259 US-Iran meeting before Jun 6: not completed; need Reuters/AP/AFP-confirmed in-person meeting between 2026-04-30 and 06-05.
- metaculus:43707 Taiwan: need check of US executive accusations through Aug 31 (June 22 "quasi-quarantine" reports post-date cutoff).
- metaculus:44406 Putin-Iran: need whether Aug 12 Caspian summit in Tehran was held, moved or postponed; Putin met Pezeshkian at a CIS summit in Turkmenistan in Oct 2026.
- metaculus:43304 Russia uprising: strongly No-leaning (AP Oct 4: ~60 detained at Moscow rally; Daily Beast Oct 5: ~2,000 marchers; no emergency/deployment reported), but evidence covers early October only; need coverage through Oct 31.
- metaculus:43941 Bass: LA County certification Nov 27, declaration Dec 1; overlaps frozen development data, so never epoch-2 eligible.
- manifold:ULun8EOAAn Sullivan: state certification targeted Nov 25.
- kalshi:KXATTYGENWI-26-R and kalshi:KXMINASGOV-26OCT04-CAZE: original conditions (swearing-in / inauguration in 2027) not yet met.
- manifold:NNlsyzOsns Hormuz: label 1 stands, but Iran made closure announcements before the May 24 cutoff (Mar 2 IRGC, Mar 4, Apr 18; Wikipedia, Al Jazeera). Whether those satisfy the SNSC/authorized-body rule decides whether the outcome was already knowable (exclusion) or the Jun 10-Jul 12 announcements decide it.
- manifold:cnlR6p5sZl, manifold:lUSdpt96lp, manifold:0g05Ecq2Ug, polymarket:0x1277... (Sofiivka), polymarket:0x4a8b... (French primary): screened only; existing blockers unchanged.

No new EXCLUDED decisions.
