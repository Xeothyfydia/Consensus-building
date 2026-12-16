# Non-economic candidates and test composition

Five candidates add 25 checkpoints to the research pool. Every transition has a new observation from a consistent series dated after the previous checkpoint day, available before the new quote and at least 24 hours before the checkpoint. At least one observation per interval differs from the prior reading. The [measurement ledger](measurements8.csv) counts 65 qualifying observations. All 20 transitions retain a new observation with an extra 24-hour delay. In 17 the last qualifying value differs from the prior value. These tests establish freshness rather than predictive relevance.

| Candidate | Series | Treatment |
|---|---|---|
| [Eastern Pacific storms](science8/README.md) | NHC named systems | Separate basin, possible shared climate drivers |
| [Heavenly Mountain](resort8/README.md) | Nearby daily temperature | Distinct operator question, indirect evidence |
| [US album ranking](streaming8/README.md) | Weekly Billboard streaming rank | Distinct cultural target, cross-platform proxy |
| [Rocket Lab](tech8/README.md) | Cumulative Electron launches | Group with Neutron by issuer in sensitivity checks |
| [SpaceX](corporate8/README.md) | Falcon 9 count | Historical sensitivity only, shared launch series |

The pool now has 22 candidate questions, 99 checkpoints and 77 transitions. Shared issuers, sectors and time windows preclude assuming 22 independent families. Keep science separately identified where the legacy category map lacks a science category. Do not assign weather questions to companies through the legacy catch-all. Review contract definitions, source versions and dependence before admission. Future metadata, sibling prices, closure dates and later releases must stay out of forecast prompts.

## Family composition

[Percentages](mix8.csv) use one vote per family with the existing eight categories. The ten excluded training checkpoint IDs are the difference between full train and the revised teacher export at 99c317ff61e953696753096869f12d3c1a32a0af. They reduce training from 185 to 184 families. Validation has 33 families. Of 66 original test families, 34 are primary and 32 previously exposed. No question moved between splits.

The original equal-family analysis remains primary. For supplemental comparisons use [weights](family_weights8.csv) on the 34 primary families. Average losses within each family first. Sum family means multiplied by the chosen weight column. Train and validation columns reproduce each reference distribution exactly. Midpoint gives both splits equal influence despite their different sizes. Effective family count from inverse squared weights is 20.38 for midpoint, with just two primary central bank families representing 18.68%. Interpret with caution. No weighting creates new independent information.

For an unweighted sensitivity panel, panel=1 selects 13 families by deterministic SHA-256 within category. This is the largest feasible exact largest-remainder allocation to midpoint with all eight categories represented. Every category is within 3.30 percentage points of midpoint. It is small, especially for inference. Keep this secondary. The target_50 column is an illustrative rounded recruitment plan for 50 families in the same categories. Prioritize independent central bank, macro and culture targets and limit additional election recruitment. New science questions can form a separate external challenge set until equivalent tags exist across splits.

Run python -B balance8.py and python -B audit8.py from this folder. The latter rebuilds the five candidates and checks against stored snapshots, the split identifiers and the earlier parent inventory. Recheck the lock with python -B blind.py using the source commit specified in PROTOCOL.md. No test scoring or changes to the frozen evaluation.
