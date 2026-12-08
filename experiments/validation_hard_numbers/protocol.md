# Validation hard-number follow-up

The eligible population is the 489 of 499 original validation prompts without a dedicated HARD NUMBERS section (318 political, 171 nonpolitical). Freeze eligibility before searching. Record the source, publication time, claim and checkpoint ID of every qualifying new measurement. Exclude repeated information, outcome revelations, and sources published after the original information cutoff. Track unsuccessful searches.

For each checkpoint with accepted new evidence, the teacher reads the frozen user input, including its original crowd quote, plus the accepted evidence. Record an individual probability and rationale before joining any labels. Retain forecasts that match the original or crowd. The teacher has previously seen aggregate validation results, so this is an exploratory retrospective follow-up.

Primary comparisons are checkpoint-weighted paired differences in Brier loss versus the original teacher and versus the original crowd on the same enriched IDs. Positive improvement means baseline loss minus new teacher loss. Use a paired family cluster bootstrap (10,000 resamples, seed 42), report political and nonpolitical results, and distinguish coverage from performance. Separately report the full-validation effect of replacing only enriched forecasts while retaining the original forecast elsewhere.
