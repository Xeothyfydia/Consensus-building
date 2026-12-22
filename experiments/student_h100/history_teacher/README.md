# Does the E09C comparison help the Codex teacher?

The pilot found no clear incremental gain. Keep the standard teacher prompt for this training version.

| Weighting | Crowd Brier | Standard | Comparison | Standard minus comparison, 95% family bootstrap interval |
| --- | ---: | ---: | ---: | --- |
| Checkpoint | 0.114024 | 0.095007 | 0.095118 | −0.000111 [−0.003855, +0.003562] |
| Equal family | 0.124139 | 0.102868 | 0.102907 | −0.000039 [−0.004685, +0.004409] |

We used the validation split only. Both arms used the full current quote. Arm 0 was the standard visible Codex prompt. Arm 1 added the immediately preceding same-event numerical block with its timestamp and the E09C instruction to identify material changes and avoid double counting. No earlier market quote was added. The comparison tests this combination, so it cannot identify separate effects of wording and history.

For each family, select the lowest SHA-256 checkpoint ID hash in each available stratum with numerical evidence at both checkpoints. This yielded 18 changed and 30 identical text pairs across 33 families. A text change need not be a new measurement. The comparison gain was −0.000993 for changed blocks and +0.000418 for repeats. Both intervals include zero. This small, enriched sample reuses validation families and cannot establish generalization or equivalence.

Twenty independent Codex worker contexts saw only their own packet with up to five unrelated families, no inherited messages, outcomes or previous answers. Worker instruction with the packet directory substituted:

> Work only in /tmp/histpilot/0x. Read only in (up to 12000 tokens). Forecast each CASE independently per instructions, supplied facts only. Write out as plain CASE n then RATIONALE: and PROBABILITY: lines for each. Reply saved only.

All 96 outputs parsed within 80 words. Exact backend snapshot and any latent recall are unverified. Predictions were frozen at 48ebdba before scoring. Run `python pilot.py --score` to reconstruct prompt hashes, verify the manifest and reproduce results with 10,000 family draws, seed 42. A positive gain favors the comparison. See results.txt for all intervals. No validation examples are used for training.
