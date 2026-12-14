# Codex with the target quote withheld

Exploratory comparison on 499 validation checkpoints across 101 events and 33 families. Forecasts frozen in 82f48c1 before joining outcome labels. No new training or test evaluation.

| Weighting | Withheld | Archived Codex | Crowd | Withheld loss minus archived Codex loss (95% interval) |
|---|---:|---:|---:|---:|
| Checkpoint | .170146 | .158957 | .163117 | +.011189 [−.007567, +.042022] |
| Family | .152742 | .118641 | .123155 | +.034101 [−.007209, +.081096] |

The archived forecasts scored better under both weightings. Both paired intervals include zero. Differences in protocol and prior exposure prevent attributing this gap solely to quote visibility.

## How the probabilities were produced

The current Codex assistant assigned Yes probabilities directly in this conversation. There was no separate API run or verified match to the historical model snapshot. The assistant used sorted event groups, checkpoint dates, questions, selected resolution clauses, numerical evidence excerpts and selected timeline excerpts. It often held probabilities constant across repeated evidence. It did not read every full packet or generate individual written rationales. The archived teacher was prompted to adjust the quote and had a different evidence presentation.

Run from this directory. packets.py reads the validation subset of the pinned teacher inputs, strips the displayed crowd fields and anchoring instructions, and checks for residual crowd wording. show.py and brief.py are excerpt helpers taking start and exclusive end indices, e.g. `python brief.py 180 263`. Additional excerpts were inspected interactively. judgments.txt records the start index and manually assigned percentages for each event in chronological order. forecasts.jsonl binds them to IDs. Run `python score.py` with NumPy to validate the mapping and reproduce scores.json using the archived teacher in prophethacks_validation, job 784 labels and paired resampling of whole families (10,000 draws, seed 42).

## Exposure limitations

This was a retrospective exercise. Prior chat included aggregate scores, specific prices and answers, including Brazilian election and Iran examples. Joint inspection across dates can reveal later developments, including later policy commentary. Some inputs still show indirect market forecasts, especially Japanese rate probabilities. The target contract quote was removed from the displayed packets. Complete blinding cannot be claimed.

An exploratory sensitivity analysis excludes six whole families listed in scores.json for earlier examples, later ECB commentary or market-implied signals. On 180 checkpoints across 27 families, the archived teacher advantage was .015503 [−.021067, +.060336] by checkpoint and .024353 [−.018142, +.074043] by family. This cannot eliminate context exposure. A controlled replication needs isolated contexts per checkpoint and fresh matched visible and withheld arms with the same model revision and neutral instructions.
