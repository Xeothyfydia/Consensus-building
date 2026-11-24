# Epoch-2 follow-up coverage

The target is 40 fresh questions for comparison with the frozen +0.221 log-odds shift. The follow-up holds eight verified questions across seven recorded event families. The original model-development and diagnostic test splits are frozen at commit `fc79add` (301 records).

Of the 23 pending records, two have family IDs absent from the frozen splits. Karen Bass’s reelection overlaps an underlying event in those splits. The Musk denaturalization question is the only remaining candidate from this group. If it qualifies, the follow-up reaches nine questions. Additional independent candidates with public pre-resolution crowd probabilities are necessary to reach 40.

The election-emergency, Carlson, and coup questions were already included in the optional expanded training snapshot. Their follow-up scores are only a holdout for the original frozen checkpoint and baseline.
