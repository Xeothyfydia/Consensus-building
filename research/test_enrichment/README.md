# Blind test enrichment, second pass

This is a separate research overlay. The frozen test inputs, splits, predictions and outcomes remain unchanged. No model ran. Selection was targeted toward accessible time series and cannot establish performance on the original population.

## Existing events

The inventory contains 443 checkpoints on 93 events in 66 families. The original text comparison used the final proposal per ID, with upgrade rows taking precedence. Nine of the 350 after-first intervals changed text. This counted wording differences, not necessarily new measurements.

* Six direct observation files supply 287 event links to 260 distinct observations by URL, period, series and value. Coverage grew from 126 to 182 checkpoints, from 28 to 40 events and from 12 to 24 families. See coverage.csv for every event, including the 53 without supplements.
* At 91 of 350 subsequent checkpoints at least one new observation became eligible, up from 70. At 68 of those, an existing supplemental series changed its latest numerical value, up from 49. These 68 intervals span 33 events and 19 families. Polls account for 44 of the 68. Without German secondary tables, 73 intervals gain observations and 52 show changes.
* The union of baseline text changes and supplemental updates is 97 intervals. This measures coverage only. The E09R validation rule compared complete numerical blocks across dates. Changing a number, receiving a new publication and changing the rendered block are different criteria.
* This pass adds 34 direct poll observations, 21 company disclosures, 28 dated weekly WTI spot observations and nine interim box-office estimates for April releases. Studio estimates and spot prices differ from the corresponding resolution measures. The Spanish poll calculation in polls2/derived.jsonl, 55 older proxies and 16 Treasury links are separate and excluded. Some new sources supersede older proxies. Do not combine them.

Run `python check_coverage.py` after replay to independently test all 443 evidence joins and preceding checkpoint increments. Run `python replay.py` here with Python 3.11 or later and assertions enabled. It joins by exact event and includes a source only before both the quote and checkpoint, with at least 24 hours to the checkpoint. Each supplements.jsonl row is cumulative within the event. Join only the matching checkpoint ID. Keep all metadata, future rows and audit flags out of prompts. The count new_releases counts newly eligible linked observations, not distinct publications. For changed_series the latest numeric values are compared within series and unit, grouping GDP vintages and retaining ties as a sorted list. The comparison uses the supplement alone. Preserve the original evidence when merging, deduplicate observations and check for superseded releases before use. The proof field and domain READMEs document the source checks. Offline replay verifies routing, not original web pages.

The optional inventory.py rebuild needs commit d701229f44b37130faca9626af015f555af9a3be from research/test-evidence-dec10. The ID and family overlap check against 2,071 train and 499 validation inputs used experiments/teacher_cpu_preflight/inputs.jsonl.gz at 99c317ff61e953696753096869f12d3c1a32a0af. No original test family IDs overlap. Earlier baseline work covered some test questions. Keep this distinction in reporting.

## New event candidates

Run `python audit_extensions.py` here to verify the four candidates against saved daily closes, timing, spread, midpoint, new visible facts and previous screened parents. The Canadian candidate has three checkpoints and the others have four. These are unscored candidates with no attached labels. The UK candidate remains the preferred addition. Independent targets can still share economic drivers.

| Candidate | Visible facts by checkpoint | Treatment |
|---|---|---|
| UK February unemployment above 5.2% | 5, 7, 10, 11 | Primary candidate. New survey updates and a payroll revision. Final update is an indirect March survey after the reference period. |
| Canada unemployment below 6.5% | 5, 7, 8 | New target. Bank of Canada summaries lag the original survey releases. Treat as a separate delayed-information candidate until original dates are verified. |
| US annual mortgage rate above 6.9% | 7, 11, 16, 21 | Sensitivity only. Two single-cutoff training questions share the underlying series. |
| Hottest October globally | 5, 7, 9, 12 | Exploratory only. 34 days of contractual trading versus the 42-day screen. Ocean averages are derived contextual measures. |

Review the candidate rules, freeze eligibility and version the combined inputs before generating predictions. Never expose later candles, close metadata or complete source archives to forecasters. Resolve separately after forecasts are frozen.
