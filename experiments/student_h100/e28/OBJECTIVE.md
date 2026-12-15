# Objective rationale audit • E28 validation pairs

Run `node objective.cjs` from this directory. Add `--cases` for a new local JSON file. This exploratory CPU analysis reuses 499 archived pairs from 33 families at 84a1c61. It uses no outcomes or judge ratings. It compares statements with the quote printed in the prompt. Hidden precision is outside this audit.

| Sample | Pairs | Base over 80 words | Student over 80 words | Reduction in percentage points (95% interval) |
|---|---:|---:|---:|---:|
| All | 499 | 174 | 0 | 34.87 [29.71, 40.79] |
| Political | 323 | 114 | 0 | 35.29 [31.41, 46.94] |
| Nonpolitical | 176 | 60 | 0 | 34.09 [23.86, 44.39] |

We counted whitespace-separated rationale words excluding field labels and probability lines. Median lengths were 73 base and 31 student. Base exceeded the limit in 27 families. R355 exceeded the limit and lacked a final probability. Among the 498 parseable base answers, 173 exceeded the limit. Allowing blank lines between fields, 325 base and 499 student answers passed both checks. The intervals resample complete families jointly 10,000 times with replacement (seed 42) and weight checkpoints equally.

## Statement checks

We inspected these flags against the answer text. A difference greater than 0.05 percentage points triggers a flag to allow for a three-decimal quote. Exact matches can still be poorly justified.

* Base had 9 discrepancies among 86 matched hold statements (R028, R118, R142, R190, R263, R298, R333, R349, R488). These moved 18–78 percentage points.
* Student had 2 among 44 matched hold statements. Both also matched the explicit percentage check (2 of 48). R227 retained 41.5% in text and submitted 41%, possibly truncation. R368 retained 40.3% and submitted 39%. Count each only once.
* R310 was the only reversal among three matched student direction statements. It said “I trim the market price” but increased 15.5% to 21%. No base statements matched the explicit percentage or direction patterns.

The phrases are deliberately narrow and differ in coverage across models. These flags identify examples and cannot estimate overall factual accuracy. Poll-share coincidences in R361 (base), R306 and R368 (student) warrant separate review. The clear result is better adherence to the length and format instructions. Factual grounding, arithmetic, deadline interpretation and causal explanations for Brier gains remain open.
