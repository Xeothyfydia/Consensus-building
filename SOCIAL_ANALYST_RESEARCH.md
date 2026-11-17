# Social-media analyst research and published reasoning

Checked 17 November 2026 for all 24 shortlisted events. The search covered public
LinkedIn posts/articles, X posts, Bluesky posts and Reddit discussions. No accounts
were contacted and nothing was posted. Search results are leads, not evidence of
expert consensus or pre-cutoff availability.

## Findings approved from archived text

### Senate control: Decision Desk HQ

An archived LinkedIn release from Decision Desk HQ, originally released 15 July
2026 and posted 16 July, assigns Republicans a **57% chance of maintaining Senate
control**. The archived capture is **11 September 2026, 22:03:27 UTC**, before the
25 October cutoff. This is an old forecast, not an estimate as of 24 October.

Published reasoning and inputs in that release:

- Democrats lead the model's generic congressional ballot average by four points.
- Trump approval is reported as 42%, versus 55% disapproval.
- The authors describe a fifty-seat Republican Senate projection plus the vice
  president's tie-breaking vote.
- Kalshi and Polymarket data are incorporated because the authors believe market
  prices can reflect breaking news before polls do.

The release does not disclose feature weights, a full derivation of the 57%
estimate, explicit counterarguments or update thresholds. Those fields remain
missing. This model is not independent of prediction markets; its LinkedIn and
publisher copies must be counted as one underlying forecast.

[Archived social release](https://web.archive.org/web/20260911220327/https://www.linkedin.com/pulse/decision-desk-hq-releases-2026-congressional-forecast-model-3ejrc).
[Matching publisher release, used for attribution only](https://www.decisiondeskhq.com/press/decision-desk-hq-releases-2026-congressional-forecast-model).

### Senate races: YouGov

An archived YouGov America Bluesky post, dated 6 October and captured **6 October
2026, 22:14:08 UTC**, reports vote shares for seven Senate races. This is useful
polling evidence, but **vote shares are not win probabilities** and the post does
not give a probability for overall Senate control. It refers to poll links in
replies; full fieldwork, sample sizes and methodology were not verified here.

[Archived YouGov post](https://web.archive.org/web/20261006221408/https://bsky.app/profile/today.yougov.com/post/3mxa7khao4k2x).

### Census-related social posts

Archived dataindex.us and National Council of Nonprofits posts discuss census
rulemaking and potential effects of proposed changes. They do not predict the
completion of a new census before the 2026 midterms; one expressly concerns the
2030 Census. They are classified as related policy/advocacy context, not direct
forecasts of the benchmark question.

## Useful leads not admitted to historical model evidence

| Source | View or explanation currently displayed | What is missing |
|---|---|---|
| Elisabeth Kendall | Discusses possible worsening shipping disruption, Houthi resilience and the importance of strike effectiveness. | A verified pre-cutoff capture and a direct forecast of the later Oman-brokered ceasefire. |
| Sibylline | Expects recognition by several Western governments, distinguishes national from full UN recognition, and explains business risks. | Archived wording and a forecast matching the nineteen-EU-state threshold. |
| Lot Sixteen | Discusses reconciliation constraints, fiscal pressure and the Byrd Rule. | Archived wording and a clear passage forecast by July 4; the live post is marked edited. |
| Marion Messmer via Chatham House | Explains uncertainty about Iranian nuclear material using lost inspection access and limited external evidence. | Archived wording and a direct forecast of inspections resuming by September. |
| Steve Roberts via NABPAC | Expects coordinated spending limits to be struck down and discusses fundraising consequences. | The short clip does not supply the legal reasoning for that expectation; the full historical podcast could not be archive-verified. |

Current official Girton and Chatham House biographies corroborate Kendall's and
Messmer's subject expertise. They do not establish what a social post said before
its cutoff and are not historical model inputs. Other credentials and account
identities require verification before weighting them as independent experts.

For Roberts, the December 5, 2025 original podcast episode was identified from the
publisher RSS enclosure. Its URL and archive check are recorded separately.
Later July 2026 episodes discussing the actual court ruling were excluded. Reposts
by the guest, his firm and NABPAC would still represent one underlying interview.

## Exclusions that matter

- A Decision Desk HQ Bluesky post dated **27 October** gives Democrats a 57%
  Senate-control probability. It is **after the 25 October cutoff** and excluded.
  It must not be confused with the much older July Republican-57% release.
- The retrieved Nate Silver X post concerns California vote-counting delays, not
  Senate-control odds. The author's reputation does not make it relevant evidence.
- One retrieved Reddit payload is only a verification screen. It supplies neither
  post content nor analyst reasoning. Future scans now detect that screen.
- Profiles, trend pages and news hubs are excluded as substitutes for individual
  historical posts. Anonymous Reddit comments are not automatically expert views.
- Social pages contain live recommendations, comments and automatically generated
  transcripts. Only the relevant archived post body can be reviewed; related posts
  and unverified current captions must not enter the corpus.

## Reasoning capture standard

For every analyst source, record the prediction and its exact target, publication
and archive times, stated evidence, causal explanation, explicit assumptions,
counterarguments and revision triggers. Separate these from **our inferences**.
Missing reasoning stays missing; do not generate a plausible explanation on the
analyst's behalf. Preserve qualifiers and distinguish a conditional consequence
from a reason to expect the condition. Published explanations are observable;
private internal thought processes cannot be reconstructed from a post.

`reviews.json` applies this structure to the archived sources. The separate
`unverified_lead_assessments.json` records reasoning visible on live pages, but
those assessments are quarantined and must not be supplied to forecasting models.
`model_additions.json` contains only the archived DDHQ and YouGov summaries, remains
`ready: false`, and does not change readiness of any existing event packet.

Files are under `data/social_reconstruction/`: discovery queries, candidate URLs,
archive records, rejected leads, per-event coverage, reviews, rationale follow-ups
and model additions. `check_social_history.py` resumes archive checks and the tests
cover individual-post classification, archive timing, redirects and challenge
pages. No paid inference was used and no historical forecasting run was started.
