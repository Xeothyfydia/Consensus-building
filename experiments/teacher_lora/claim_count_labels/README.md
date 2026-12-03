# Claim-count-rule labels

Training targets for a LoRA run that follows the frozen claim-count rule tested on fresh batches 1 and 2. Under that rule the model sees evidence only when a packet has two or more claims.

- **Source packets:** `updated_dataset/updated_teacher_packets.zip` (sha256 `3dd26c48…`), train and validation splits only. The test split and both fresh batches are untouched.
- **Two or more claims** (166 train, 55 validation): one teacher judgment per packet in the existing answer schema (`judgment`, `evidence`, `counterpoint`, `rationale`, `log_odds_shift`). The shift is restricted to the rule's three actions: +0.1, −0.1 or 0. Every answer passes `runtime.parse(..., legacy=True)`.
- **Fewer than two claims** (334 train, 45 validation): listed with `answer: null` and `source: "rule"`. Their target is hold, and the model sees them without evidence.
- **Outcome blindness:** labels were written from packets only. No `*_scores.jsonl` outcome field was read, and the build script reads score files only for family names in the leakage check.
- **Leakage check:** no event key or family from either fresh batch (115 questions) appears in train or validation.

## Where each label comes from

| Source | Train | Validation | Notes |
|---|---|---|---|
| Earlier teacher labels, unchanged | 31 | 0 | Already 0 or ±0.1. |
| Earlier labels, shift mapped to ±0.1 | 7 | 0 | Moves of 0.08 to 0.25 became ±0.1. One 0.05 trim on information that was already public became 0. |
| New labels (`train_labels.py`, `validation_labels.py`) | 41 | 55 | Written for this set. |
| Template, no change | 87 | 0 | Background-only packets: a congressional roster entry or California's map change plus a rules reminder. |

## Label mix

| Split | Raise | Lower | Hold |
|---|---|---|---|
| Train (2+ claims) | 4 | 8 | 154 |
| Validation (2+ claims) | 3 | 0 | 52 |

A move was given only when a claim was dated after or close to the crowd quote, or set a concrete threshold the crowd seemed to miss. Background that was already public got hold.

## Known weakness

Most packets with two or more claims in this archive are background plus a restated rule, not the dated news the fresh batches contain. As a result 93% of the training targets are hold. A model trained on them will probably learn to hold almost always, which would give up the gain the untrained model showed on fresh batch 2.

## Rebuild

```
python experiments/teacher_lora/claim_count_labels/build_labels.py
```
