# Blind test enrichment, first pass

This is a separate research overlay. The frozen test inputs, splits, predictions and outcomes remain unchanged. No model ran. Selection was targeted toward accessible time series and cannot establish performance on the original population.

## Existing events

The inventory contains 443 checkpoints on 93 events in 66 families. The original text comparison used the final proposal per ID, with upgrade rows taking precedence. Nine of the 350 after-first intervals changed text. This counted wording differences, not necessarily new measurements.

* The three facts files contain 195 event links representing 168 distinct observations by source URL, period, series and value. There are 126 supplemented checkpoints across 28 events in 12 families. See coverage.csv for all events, including zeroes.
* At 70 subsequent checkpoints at least one supplemental observation became eligible. At 49 of those, a previously observed series had a different latest numeric value (24 events, 10 families). With German secondary poll tables excluded those counts become 52 and 33. Election polling accounts for 34 of the 49. Treat related poll questions as clustered.
* The union of baseline text changes and supplemental updates is 77 intervals. This is coverage, not an E09P decision rule. Survey samples, pollsters and definitions can change. A new observation can repeat an old value. A changed value need not be substantively important.
* The remaining 65 events have no new supplement in this pass. The 55 market proxies and 16 Treasury links are excluded for uncertain historical availability. No synthetic numbers were generated.

Run `python replay.py` here with Python 3.11 or later and assertions enabled. It joins by exact event and includes a source only before both the quote and checkpoint, with at least 24 hours to the checkpoint. Each supplements.jsonl row is cumulative within the event. Join only the matching checkpoint ID. Keep all metadata, future rows and audit flags out of prompts. The count new_releases counts newly eligible linked observations, not distinct publications. For changed_series the latest numeric values are compared within series and unit, grouping GDP vintages and retaining ties as a sorted list. The comparison uses the supplement alone. Preserve the original evidence when merging, deduplicate observations and check for superseded releases before use. The proof field and domain READMEs document the source checks. Offline replay verifies routing, not original web pages.

The optional inventory.py rebuild needs commit d701229f44b37130faca9626af015f555af9a3be from research/test-evidence-dec10. The ID and family overlap check against 2,071 train and 499 validation inputs used experiments/teacher_cpu_preflight/inputs.jsonl.gz at 99c317ff61e953696753096869f12d3c1a32a0af. No original test family IDs overlap. Earlier baseline work covered some test questions. Keep this distinction in reporting.

## New event candidates

Run `python audit_extensions.py` here to verify the three candidates against saved daily closes, timing, spread, midpoint, new visible facts and previous screened parents. Each has four checkpoints. These are unscored candidates with no attached labels. Only the UK event is proposed for primary inclusion. Independent targets can still share economic drivers.

| Candidate | Visible facts by checkpoint | Treatment |
|---|---|---|
| UK February unemployment above 5.2% | 5, 7, 10, 11 | Primary candidate. New survey updates and a payroll revision. Final update is an indirect March survey after the reference period. |
| US annual mortgage rate above 6.9% | 7, 11, 16, 21 | Sensitivity only. Two single-cutoff training questions share the underlying series. |
| Hottest October globally | 5, 7, 9, 12 | Exploratory only. 34 days of contractual trading versus the 42-day screen. Ocean averages are derived contextual measures. |

Review the candidate rules, freeze eligibility and version the combined inputs before generating predictions. Never expose later candles, close metadata or complete source archives to forecasters. Resolve separately after forecasts are frozen.
