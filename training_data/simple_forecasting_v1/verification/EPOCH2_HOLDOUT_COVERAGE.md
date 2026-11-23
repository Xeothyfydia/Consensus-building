# Epoch-2 follow-up coverage

The target is 40 fresh questions for comparison with the frozen +0.221 log-odds shift. The follow-up holds six verified questions across five recorded event families. The original model-development and diagnostic test splits are frozen at commit `fc79add` (301 records).

Of the 61 pending verification records in the current queue, 12 have a family ID absent from the frozen splits. This is an upper bound before checking shared underlying events, timing, criteria and label evidence. Even if all 12 qualify, the follow-up reaches only 18 questions. Additional candidates with public, pre-resolution crowd probabilities are necessary to reach 40. Use the underlying event as the unit for overlap review because differently named family IDs can describe the same race or decision.

The election-emergency question was already included in the optional expanded training snapshot. Its follow-up score is only a holdout for the original frozen checkpoint and baseline.
