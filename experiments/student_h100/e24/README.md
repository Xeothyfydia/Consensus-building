# E24 · A40 contract wording

The researcher supplied aggregate output from the notebook at 286f2c4. Both crowd scores were reproduced from frozen validation data. The raw archive from 6d37405 was checked against the prompt digest, model revision and adapter hashes. Running python e24/audit.py reproduces all 12 model scores and prints movements above 25 percentage points. All 180 outputs parsed. Gains equal comparator Brier minus arm Brier.

Across four contracts in one family (20 checkpoints), the student improved by 0.003298875 with both changes. Repeating the Yes question alone captured 94.3% of that gain. The combined arm beat crowd by only 0.0000248. The base model deteriorated under each change. On a single Cabinet contract (five checkpoints), clarifying the negative option hurt both models. Keep both analyses separate. Neither supports a general prompt change. Review individual responses for direction errors and outlier influence before inferring mechanism.

## Raw answer audit

Seven base-model changes exceeded 25 percentage points relative to the same-ID control. None did for the student. The threshold is descriptive and was chosen after the run. The archive records final text and parsed probabilities, without an independent token termination flag.

* Three combined-arm changes on the two ceasefire contracts added 2.125 summed Brier loss, or 75.0% of the net deterioration on 20 rows. On September 13 and September 1 the base model treated a July 8 collapse as decisive despite recognizing an August 7 window start. On September 24 it changed 0.9575 to its exact complement, 0.0425, and described the high Yes quote as confidence in No.
* On October 21 the time-only answer moved the blockade forecast from 0.11 to 0.99. The October 17 entries described the blockade stopping exports and a cryptocurrency freeze. They did not announce that the blockade had ended.
* On October 19 the negative-option clarification shifted 0.402 to 1. The base answer claimed no departures through December 31 while acknowledging that the deadline lay in the future. This one change adds 0.838396 summed loss, equal to the net deterioration across five rows.

The frequency of large movements measures sensitivity. It cannot establish better reasoning. Retain the original prompt.
