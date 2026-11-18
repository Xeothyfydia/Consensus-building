# Evidence-supported critique of the consensus anchor

This prompt experiment asks the model to check supplied arguments for logical gaps and unproved assumptions, and adjust the dated crowd probability only when cited pre-cutoff evidence supports the weakness and the direction of change. A speculative weak point is insufficient. Supplied analyst arguments are explicitly not treated as a transcript of the crowd's reasoning. The model must not claim the evidence was overlooked by humans.

The model chooses hold, increase or decrease and a continuous probability. A small, evidence-proportional change is requested, but no numerical cap or adjustment grid is enforced. Validation requires a hold to equal the anchor and changes to match the stated direction and cite supplied sources. Format retries do not load outcomes or diagnostic scores. Brief evidence explanations are requested, not private internal deliberations.

The experiment uses the same original dated factual and analyst packets as the earlier raw editor, excluding its prior predictions, the independent AI numeric estimate and unverified-scope numerical expert odds. Relevant qualitative analyst arguments remain. Existing host retrieval results are reused; this is critique of the supplied archived evidence, not a fresh internet search. No outcomes, post-event audit documents, source-review feedback or prior model answers are supplied initially. If a format retry is needed, only the model's answer from that same new call is returned for correction.

The pinned pre-event Qwen 7B model runs locally with verified weight hashes, no internet tools, blocked Python socket connections and no paid inference. Run metadata and raw responses are retained under `critique_runs/`; a separate scoring process loads provider labels after predictions are frozen.

These ten selected events were already exposed during earlier research. Results are descriptive prompt-comparison diagnostics, not a new held-out benchmark. Temporal, outcome and source-fidelity reviews remain pending. No new outputs are promoted to approved training data by this experiment.

Reproduce with `work/local-teacher-venv/bin/python run_consensus_critique.py`, then `python score_consensus_critique.py`. Prompt text and validation are in `run_consensus_critique.py`.

## Completed pilot

All ten events returned valid structured forecasts on the first call: nine holds and one increase, with no format retries. The only change was the IAEA inspection question, from 20% to 30%. This demonstrates a model-selected magnitude beyond the previous five-point bound; it is not evidence that this magnitude was well calibrated.

| Method | Event-mean Brier | Family-balanced Brier |
| --- | ---: | ---: |
| Crowd alone / previous development-selected blend (w = 0) | **0.041017** | **0.042704** |
| Independent AI | 0.176250 | 0.190139 |
| Naive blend | 0.091472 | 0.097633 |
| Earlier raw grid revision | 0.050257 | 0.052231 |
| Earlier source-repaired revision | 0.044719 | 0.046483 |
| New logical-gap critique | 0.046017 | 0.045481 |

The new prompt improves on the earlier raw revision but still loses to crowd alone. Event-mean results also lose to the earlier source-repaired revision, while family-balanced results reverse that latter ordering. This illustrates the fragility of comparisons on nine selected families. Unlike the original raw editor, this run hides the independent numeric estimate and unverified-scope expert odds, so the comparison does not isolate prompt wording alone.

The IAEA increase accounts for the entire 0.005 event-mean Brier loss against crowd. Its provider outcome is No; the individual Brier increases from 0.04 to 0.09. The cited article includes a US claim of agreed access alongside an Iranian denial of scheduled inspections at the target sites. The model mentions disagreement without explaining why it supports an increase or the ten-point size. This concern was identified from the source before scoring; the output is retained unchanged.

Several holds have generic explanations and do not demonstrate active assessment of a specific assumption. No response establishes that it identified information missed by humans. Source-review notes are recorded separately in `consensus_critique_review.json`; none is approved for training. See `consensus_critique_scores.json` for frozen-file hashes and event-level results. All 81 automated tests pass. No paid inference was used.
