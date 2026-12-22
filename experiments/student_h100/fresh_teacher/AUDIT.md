# Fresh teacher export

Run `python build.py` and then `python verify_export.py` from this directory. The verification script regenerates `quality_review.json`. The manifests match commit 0a8888f.

All 2,061 eligible training IDs across 184 families match in order after the ten original exclusions. All prompts match the 225 individual replication hashes or the 825 ordered packet hashes covering 1,836 additional examples. All crowd quotes match the source probabilities numerically. All assistant texts match the frozen responses after trimming outer whitespace. Each batch contains at most one example per family.

The automated screen flagged 74 examples. Review the 44 moves of at least 20 percentage points for direction and proportionality and the 30 rationales mentioning a year absent from the prompt for factual support. This year check scans four-digit strings and can flag counts. No flags occurred for exact duplicate rationales, endpoints, fewer than 15 words, or the selected repetition and meta-language patterns. All rationales meet the 80-word maximum.

These checks cannot verify every claim, rule out model recall, or establish out-of-sample accuracy. The 225 replication examples are now training data and cannot independently evaluate the student. All first valid answers are retained without edits or exclusions. No training was performed.
