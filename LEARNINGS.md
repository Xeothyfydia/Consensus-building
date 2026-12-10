# Historical market calibration

## What to use at forecast time

Start with the checkpoint's quoted probability of Yes. A favorite's lead alone gives no empirical reason here to increase its probability. Evaluate dated information against the exact contract before adjusting. The current training screen supports leaving a blanket favorite adjustment disabled.

## How CodexProphet implemented this

The ProphetHacks account describes two distinct resources. Category skill files guided evidence gathering and flagged domain-specific traps. For Learnings.md, the team analyzed thousands of resolved Kalshi markets, checking underconfidence and overconfidence by category and time before close. They backtested small directional changes from the quoted probability using Brier score and distilled statistically meaningful historical patterns into a file the agent consulted during forecasting. Their reported +0.0369 edge applies to the whole system over the evaluation period. The article does not isolate the contribution of the file. [ProphetHacks, “Calibration from history,” Figure 3](https://www.prophetarena.co/research/prophethacks)

## First training screen

From the frozen training-quality export, exclude the ten checkpoint IDs listed for strict family holdout. The remaining 2,061 checkpoints cover 426 events in 184 families. Join the binary Yes resolution by event key. For each quoted probability above 0.5 add 0.02, below 0.5 subtract 0.02, leave ties unchanged, and clip to [0,1]. Gain is crowd Brier minus adjusted Brier. Equal-family weighting first averages checkpoint gains within each family.

| Training slice | Checkpoints | Families | Checkpoint gain | Equal-family gain |
|---|---:|---:|---:|---:|
| All | 2,061 | 184 | −0.00128 | −0.00242 |
| Political | 1,242 | 50 | −0.00064 | −0.00143 |
| Nonpolitical | 819 | 134 | −0.00225 | −0.00279 |

This descriptive screen provides no positive evidence for routinely sharpening the crowd. It does not establish an edge for the opposite adjustment.

## How a conditional rule earns a place

Record the domain, time to scheduled close as known at the quote, direction, adjustment size, event and family support, and paired Brier gain. Evaluate a candidate on later quotes using only outcomes already public before those quotes and holding entire event families apart. Compare against the unchanged crowd under checkpoint and equal-family weighting with family-bootstrap intervals. Freeze the resulting file before comparing otherwise identical teacher prompts with and without it. The horizon-specific and forward tests are pending.
