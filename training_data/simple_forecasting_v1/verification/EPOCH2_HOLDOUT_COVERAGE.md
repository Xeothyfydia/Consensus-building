# Epoch-2 follow-up coverage

The target is 40 fresh questions for comparison with the frozen +0.221 log-odds shift. The follow-up holds nine verified questions across eight recorded event families. The original model-development and diagnostic test splits are frozen at commit `fc79add` (301 records).

Of the 22 pending records, only Karen Bass’s reelection has a family ID absent from the frozen splits, and it overlaps the underlying mayoral runoff in those splits. Additional independent candidates with public pre-resolution crowd probabilities are necessary to reach 40.

The election-emergency, Carlson, and coup questions were already included in the optional expanded training snapshot. Their follow-up scores are only a holdout for the original frozen checkpoint and baseline.
