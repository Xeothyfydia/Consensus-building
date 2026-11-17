# Historical perspective expansion

This pass expands the 24-event cohort with event details, competing explanations, expert commentary and public or stakeholder views. All accepted material must come from a reviewed archive capture strictly before its checkpoint. Search results are discovery leads, including when the search engine ignores a date filter. They never become forecast evidence by themselves.

Completed: 114 additional archive checks and 28 additional unique reviewed sources, bringing the collection to 66 sources across all 24 events. Analyst perspectives appear for 14 events and public/stakeholder perspectives for six. All 305 checkpoint narratives remain provisional. Sixty-five tests pass; no new model calls or inference charges were incurred. Having one source does not establish sufficient coverage.

## Narrative files

`event_narratives/` contains one readable narrative for the latest staged checkpoint of each event. `checkpoint_narratives.jsonl` contains all 305 checkpoint versions. Each narrative identifies the exact question, the distinction most likely to cause a mistaken forecast, reviewed developments, attributed analyst arguments, public views and remaining gaps. Dates attached to archive captures establish source availability; they are not necessarily dates of the underlying events. Empty sections remain explicit rather than being filled with invented material.

Examples with materially different perspectives:

- **Census:** Margo Anderson’s documented census-history expertise supports an argument about data quality and civil-rights uses. An archived reader comment challenges demographic collection on privacy and surveillance grounds. The reader does not inherit Anderson’s expert status. Both arguments concern policy design, not a measured probability of a new census being completed in 2026.
- **Mali:** the Washington Post and Anadolu describe US deliberations, but share the same underlying report and count as one evidence family. Archived Metaculus factors include sovereignty, Russian presence and US disagreement against intervention, alongside JNIM growth and Russian failures favoring intervention. Contributor identities and human-only participation remain unverified.
- **Waymo:** company growth plans are paired with its regulatory filing describing accessibility and civic support, and San Diego transit/taxi objections seeking local control. The company summarizes the stakeholder submissions; this is not an independent survey or separately verified collection of all underlying letters.
- **Lebanon:** US and Israeli implementation announcements are compared with local mayors’ reports of little change and a security source’s account of incomplete withdrawal. Central announcements are not automatically treated as evidence of completed deployment.
- **India–US trade:** an identified former assistant USTR describes opportunities to defer difficult issues, while another named specialist emphasizes sunset clauses and political constraints. Both opinions share an edited interview article, so they do not constitute independent reports of completed negotiations.
- **Iran:** reported disagreements over inspection promises are separated from actual access. Security Council analysis describes Western demands and Chinese/Russian objections, while the Quad statement is retained as an interested government position.

## Expert priority

`perspective_weighting.py` makes the provisional policy explicit:

| Opinion category | Argument priority |
|---|---:|
| Relevant expertise documented in reviewed archived material | 3 |
| Institutional specialist analysis without a completed personal-credential audit | 2 |
| Unverified analyst, reader or community commentary | 1 |
| Primary factual document | Not an opinion vote |

These priorities are experimental editorial settings, not empirically calibrated forecasting weights. Relevant expertise does not make a claim true or remove political, commercial or institutional incentives. Qualitative arguments remain qualitative. We do not infer numerical odds from words such as “likely,” approval polls, vote shares, conditional seat counts or popularity metrics.

An optional numerical pool requires at least two independent, audited expert forecasts explicitly about the exact target event. Each included quote, identity and cutoff must be checked. Reposts are grouped, and public predictions can contribute at most twenty percent of that pool, regardless of volume. No newly weighted probability is published in this pass because those requirements have not been met. The existing dated benchmark crowd/market proxy remains separate.

## Public commentary limitations

The targeted Reddit checks returned no usable pre-cutoff captures. Their search results are retained as leads, not evidence. Usable public/stakeholder perspectives instead include an archived newsletter discussion, a Metaculus factor list, local officials’ comments and stakeholder submissions summarized in a regulatory filing. These are convenience samples and do not establish what the general public believes. Upvotes, views, comment counts and support-letter counts do not increase a view’s forecasting weight.

## Existing model results

No model calls were made and no forecasts were rerun during this expansion. The earlier 32 teacher records still refer to their original evidence, recorded at commit `5dcde59`. Their saved request bodies remain the authoritative inputs; they must not be presented as forecasts using the expanded corpus. See `teacher_dataset_versions.json`.

No records are promoted to training-ready. Actual first-public-outcome timing, family splits, source sufficiency and explanation fidelity still need review. A provider resolution date can lag public knowledge, so a packet’s existence does not establish a valid unresolved forecasting episode.

## Rebuild

```sh
python build_training_inventory.py
python prepare_training_checkpoints.py
python build_checkpoint_narratives.py
python -m unittest discover -q
```

Archive checks and text extraction are separate from manual source approval. Credentials are unnecessary for these narrative-building steps.
