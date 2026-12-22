# Revised Codex targets for Qwen3.5-2B

Use this directory's train.jsonl for the revised arm only. The original export and frozen replication answers remain unchanged. Before training run `python experiments/student_h100/fresh_teacher/revised/verify.py` from the repository root and require success and the following SHA-256 for the actual input file.

`f71cee7cf765b3c5d7aea2c7b4774c4d260daafac90cd5df400896748e245b48`

The 42 reforecast IDs come from ../grounding/review.csv. The other 2,019 lines remain byte identical. All 2,061 IDs, 184 families, original order, system and user turns and full precision quotes are preserved. Two replacements correspond to replication rows, so this derivative cannot reproduce the original replication analysis.

We used 34 isolated Codex worker contexts with no inherited history, at most one case per family per packet, and the original system and user turns. Workers received no old answers or outcomes. The instruction with the directory replaced was

> Work only in /tmp/fg42/0. Read only in. Forecast each CASE independently per instructions. Use only supplied facts, check every claim, no outside knowledge. Write out as plain CASE n then RATIONALE: and PROBABILITY: lines for each. Reply saved only.

A model review compared each response with the supplied material and contract. Two additional fresh single-case sessions replaced overstatements before use. The Booker retry distinguished observation dates from event dates. The Thompson retry avoided attributing an unlabeled rating to CA-04. approved.jsonl records each accepted answer, worker packet hash and review note. No selection used realized outcomes. 24 estimates matched the crowd, 18 differed, and the largest absolute move was 17 percentage points.

The original automated screen on the revised export identified only the 32 previously retained large moves. Verification checks the original file and approved answer hashes, coverage, packet reconstruction, output format, probabilities and exact export bytes. It can recreate a missing export with --export. Grounding review is model-based, limited to the flagged cases and does not establish independent factual accuracy or eliminate model recall. No historical pilot responses, validation or test examples were added. No training has run on this version.
