# E28 quantitative rationale audit

This second pass uses 499 validation pairs from 33 families and no outcomes, new model calls or external evidence. The inputs are the archived E28 responses and the information available to each forecast. From this directory run `node quantitative.cjs` with Node 18+ to regenerate [the results](quantitative.json). The 98 selected response records include matching and mismatching comparisons and dates. They are not 98 errors.

| Screen | Original 2B | Codex-trained 2B |
|---|---:|---:|
| Inconsistent countdowns / explicit eligible countdowns | 29/37 | 0 eligible |
| Incorrect signed percentage ordering / eligible comparisons | 4/36 | 0/1 |
| Responses with an unmatched percentage / responses using % | 32/213 | 4/279 |
| Changed forecast coinciding with a percentage / responses mentioning polls in both prompt and answer | 1/94 | 2/123 |

These are post hoc checks designed after reading examples. Wording determines eligibility. The data establish particular errors and differences in what the models choose to state. They cannot estimate comparative accuracy on the same arithmetic tasks. Counts overlap across screens and repeated checkpoints share evidence.

## Calendar and arithmetic

The calendar check uses the first explicit future date including year directly linked to a duration by “leaving” or “which is”. It compares the stated target to the prompt date in UTC calendar days. Allow one day, one week or 31 days respectively for day, week and month claims, using 30.4375 days per month. This checks arithmetic conditional on the target the model gave. It does not establish the correctness of the target itself. R014 gave 16 days from August 10 to October 4 instead of 55. R033 gave 594 days from February 7 to December 31 instead of 327. The student did give historical durations outside this screen. Its 123 days from November 21, 2019 to March 23, 2020 was accurate in R127, R330, R356 and R397, all the same historical example.

We reviewed the four flagged comparisons in context. R139 called 0.6% below 0.6%. R269 said 0.8% exceeded 2%. R323 called 1.5% below 0.5%. R369 called 55.37% below 50% and attributed March cash referendum data to a June initiative. Range hyphens are excluded from negative signs when immediately preceded by a digit. Additional base errors outside the comparison pattern include R229, where 0.9% was 0.1 points from the 1.0% lower bound rather than the claimed 0.5 points, and R327, which put the candidate with 15% ahead of the one with 22%.

## Grounding and polls

The percentage screen compares unsigned magnitudes carrying a percent sign against the prompt, excluding URLs, and allows the displayed crowd price, final forecast and their complements. It cannot detect all wrong signs, mismatched units or wrong entities. A missing literal match can reflect valid arithmetic or formatting. R213 and R431 contain Latvian poll values printed without percent signs in the prompt. R301 correctly added 47, 34.3 and 6.9 to get 88.2. Do not count these flags as hallucinations.

All four student flags were inspected.

* R132 gave Lula a 34.3% lead and said Bolsonaro's share was missing. The poll explicitly gave Bolsonaro 34.3% and Lula 47%, a 12.7-point gap. The unmatched 35% was framed as hypothetical.
* R139 used 0.65%, the midpoint of 0.6–0.7%. That number is derivable. The rationale also described 0.6% as supporting the upper end.
* R148 subtracted two candidate rejection rates from 100 and assigned the remainder to Moura. The arithmetic yields 22.8%, but the packet supplied no basis for treating the rejection rates as mutually exclusive voting choices.
* R426 attributed a 43.5% first-round chance to a poll reporting 43% vote intention. The poll did not give that event probability.

A literal match can also hide an error. Base R268 combined a 54% share from one matchup with 47% from another. The supplied Baumgartner–Conroy pair was 53–47. Base R368 treated a duration of 4min20s as 4.33% of votes.

For the overlap check we required a poll reference in both texts, a changed interior probability and the same percentage in the rationale and prompt. Base R361 explicitly aligned the chance of winning with 37% voter support. Student R306 moved from 26% to 30% while distinguishing the runoff and first round. Coincidence alone is inconclusive. Student R368 submitted 39% while explicitly retaining 40.3%. The 39% belonged to Lula in a question about Bolsonaro. This confirms a written inconsistency but does not identify the cause.

## Implication

The student avoided many erroneous countdown claims while rarely attempting them. For a fair ability test, require both models to answer the same intermediate questions on matched packets with precomputed answer keys. Score abstentions, attempted accuracy and total accuracy separately. Preserve the original validation results and reserve independent families for confirmation.
