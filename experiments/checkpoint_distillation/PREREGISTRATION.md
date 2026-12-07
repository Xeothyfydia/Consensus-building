# Checkpoint teacher pilot

Use the pinned upstream files and outcome-blind selection in `pilot.py`. Prefer hard
numbers, then reusable blinded labels, with a seeded order within each tier. Cap
each event at two checkpoints and each split at 150 train and 60 validation.
Use the inherited split. Drop records with no eligible fact, and log their IDs.

The primary teacher gate is paired on covered train checkpoints. Compare legacy
Claude probability and a 50% log-odds blend with the crowd within the inclusive
10–90% crowd band, retaining crowd outside the band. Each candidate must have
lower event-weighted Brier than raw crowd, Platt and scheduled horizon-Platt.
The calibration pilots use fixed L2 logistic regression (C=1) with event and
family weights, leave-one-family-out train predictions and train-only validation
fits. Bootstrap families 4,000 times for paired 95% intervals. Direction, rather
than interval exclusion, is the gate. This pilot cannot establish a result.
Report coverage and crowd fallback for uncovered rows on the full pilot as well.

Legacy forecasts were generated before this pilot using their original blinded
hard-number inputs. Their gate is evidence about reuse of those forecasts only.
If they pass, audit their original timing, deadline exposure and rationale text
before using them as student targets or changing the teacher. No test scoring.

For the student phase, preselect Qwen2.5-1.5B-Instruct, pinned before 2026-03-16.
Use a single fp16 GPU, gradient checkpointing, LoRA rank 8 on q/v, batch size 1,
gradient accumulation 8, 1,024 total tokens and two epochs. Select each arm's
epoch by overall validation Brier, with earlier epoch breaking a tie. Retain
only if family-weighted Brier beats crowd and overall validation Brier improves
on direct teacher with crowd fallback. Apply the same validation criteria to
frozen, probability-only, outcome-filtered, per-fact and direct outcome arms.
Outcome-filtered targets are selected using training outcomes only. Outcomes
never appear in an input prompt.

## Recovery run after the 3-of-210 response failure

Before any new outcome scoring, run a fixed diagnostic smoke test of 20 train
checkpoints. Include the gasoline case from the failure analysis and sample 19
other train checkpoints using seed 604. Proceed only with at least 18 valid
probability-and-rationale responses and after checking that the gasoline
rationale distinguishes the earlier quote from the future contract observation.
The smoke step does not read outcomes or compute Brier.

For the fresh 210-row rerun, require at least 135/150 train and 54/60 validation
forecasts. Below either threshold, report the scores descriptively and mark the
gate inconclusive. The existing event-weighted paired Brier rule and crowd
fallback reporting still apply. Save raw responses locally for diagnosis and
publish parsed forecasts and aggregate scores. Both the publisher and student
check that the score file matches the forecasts being used.

## Second teacher comparison

Run Qwen2.5-7B-Instruct in fp16 on a single free T4/P100 with CPU offload
if needed. Pin it to the last revision before 2026-03-16. Use the recovery
pilot's same 210 rows, prompt text and trimming tokenizer, smoke test,
generation limits, and Brier and coverage gates. Each model uses its native
chat template. Compare event- and family-weighted Brier with the published
Qwen3-4B run and report paired family intervals on all the same slices.
Use crowd fallback on missing rows for this comparison. Improvement over
the first teacher alone does not qualify for student training. Test remains
deferred. The review of large moves did not use row outcomes and was not
used to select or alter comparison prompts.

## Phi-4-mini comparison

Run Microsoft Phi-4-mini-Instruct on a single free GPU in fp16, pinned to
the last revision before 2026-03-16. Reuse the same 210 checkpoints, prompt
text, reference trimming tokenizers, generation caps, smoke test and gates.
Phi uses its native chat template and a 1,536-token input ceiling to allow
for tokenizer differences without shortening the shared text. Report paired
Brier and family-bootstrap intervals against both published Qwen teachers.
The train gate still requires beating crowd, Platt and horizon-Platt with
the existing coverage requirements. Test scoring remains deferred.

## Phi evidence-scoring follow-up

Use the same pinned Phi revision and 210 checkpoints, with an outcome-blind
prompt asking for raise, lower, or hold rather than a probability. A move must
cite a displayed numbered fact. Show up to eight already filtered dated facts
alongside existing prompt context. Hold when no eligible fact is displayed.
Keep model failures separately visible and use crowd fallback for them. Use
the same smoke selection and coverage minima as the direct teacher pilot.
Report successful model ratings separately from deliberate no-evidence holds.

Fit logit(crowd) + beta × direction with beta constrained to [0, 2], an
event-weighted logistic loss and fixed 0.05 × beta² penalty. Hold leaves crowd
unchanged. Report train with leave-one-family-out fits and validation with a
train-only fit. Compare to crowd, Platt, horizon-Platt and direct Phi using
paired family-bootstrap intervals and the existing reporting slices. Call the
result promising only with adequate coverage, lower event-weighted validation
Brier than all four references, and lower family-weighted validation Brier
than crowd. The validation split was inspected in earlier experiments, so
any signal requires confirmation on fresh families. Test remains deferred.

## Phi evidence prompt revision

Keep the pinned model, rows, split, fit, coverage requirement and Brier
criteria. Change the rating prompt to default to hold and require a cited
fact to explain why the quoted YES probability is too high or too low.
Before recommending a move, check the target entity, period, units, and
inequality, and give the strongest case for keeping the crowd price.
Save the revision in a separate output directory. Report direction counts
and the unpenalized train loss derivative at zero. This is a prompt
iteration on reused families. Treat results as exploratory and keep test
deferred.

## Gemma 3 evidence comparison

Use google/gemma-3-4b-it at the latest model revision before 2026-03-16.
Keep the revised Phi evidence instructions, dated fact selection, 210 rows,
smoke and coverage requirements, and scorer. Use Gemma's native chat
template with a 1,536-token safety limit on the unchanged prompt text.
Run in fp16 on one GPU. The pinned validation families have already
been used, so treat this comparison as exploratory. Test remains deferred.

## SmolLM3 evidence comparison

Use HuggingFaceTB/SmolLM3-3B at the latest revision before 2026-03-16,
with the same evidence prompt, rows, coverage and scoring criteria as
the revised Phi/Gemma notebook. Use its native chat template with thinking
disabled, fp16 on one GPU and a 1,536-token safety limit for unchanged
prompt text. The public model is ungated. Keep the test split deferred.
