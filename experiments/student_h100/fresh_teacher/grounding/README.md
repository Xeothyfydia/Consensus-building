# Fresh teacher grounding review

At commit `462d5c34e622662bf2dc0a85c20278650b4fe642`, the automated checks flagged 74 of 2,061 training examples. This follow-up compared each flagged rationale with its own system and user messages. [Review by checkpoint](review.csv) records the recommendation and supporting reason. No outcomes or external sources were used.

| Trigger | Reviewed | Retain | Reforecast |
| --- | ---: | ---: | ---: |
| Move of at least 20 percentage points | 44 | 32 | 12 |
| Year absent from prompt | 30 | 0 | 30 |
| Total | 74 | 32 | 42 |

The system instruction limits evidence to supplied information. Retain means the key factual premises and direction of reasoning were defensible under that rule. A large adjustment alone did not disqualify a forecast. The review cannot establish whether the exact probability is calibrated. Reforecast means at least one material premise was missing. That finding alone establishes neither factual inaccuracy nor outcome leakage.

The 42 recommendations span seven families. US midterms account for 34, including repeated uses of the same historical claim across checkpoints. Dropping these rows would disproportionately remove examples from one family. For a revised training set, regenerate both the probability and rationale from each original prompt in isolation, blind to previous answers and outcomes. Review the replacements and keep the original version available for comparison.

This was a targeted, single-reviewer model audit. The remaining 1,987 examples were outside the review. A random sample of them would help check for unsupported claims that omit years and accompany small adjustments. No training inputs were changed.

Source train.jsonl SHA-256 `4c8f28415be1fcaeaead8faf7ba0e4497bfe16a3633e0bf1bfbdb41d236f7ab1`.
