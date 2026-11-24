# Epoch-2 follow-up coverage

The target is 40 fresh questions for comparison with the frozen +0.221 log-odds shift. The follow-up holds eight verified questions across seven recorded event families. The original model-development and diagnostic test splits are frozen at commit `fc79add` (301 records).

Of the 24 pending verification records in the current queue, 3 have a family ID absent from the frozen splits. This is an upper bound before checking shared underlying events, timing, criteria and label evidence. Two of those questions, Karen Bass’s reelection and Democratic control of both chambers, overlap underlying events in the frozen splits. The Musk denaturalization question is the sole remaining candidate among these three and is pending verification. If it qualifies, the follow-up reaches nine questions. Additional candidates with public, pre-resolution crowd probabilities are necessary to reach 40. Use the underlying event as the unit for overlap review because differently named family IDs can describe the same race or decision.

The election-emergency, Carlson, and coup questions were already included in the optional expanded training snapshot. Their follow-up scores are only a holdout for the original frozen checkpoint and baseline.
