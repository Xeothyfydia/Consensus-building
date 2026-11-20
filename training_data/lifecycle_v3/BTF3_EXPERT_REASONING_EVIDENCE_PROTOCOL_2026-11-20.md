# BTF-3 expansion: source retrieval and expert-reasoning audit

**Status 2026-11-20: research workflow added, not executed against upstream data in this session. No newly approved events.**

## Official source

Dataset: https://huggingface.co/datasets/futuresearch-ai/BTF-3

`fetch_btf3_source_rows.py` retrieves exact ID-matched rows from Hugging Face's dataset-server API, with explicit dataset config and split. Check the upstream viewer for the actual config and split before running. It stores **original source rows in audit-only files** and writes conservative review manifests whose readiness flags default to false. Do not put raw rows containing outcomes into a model prompt. The script uses the exact `id`, `question_id`, `uuid` or `event_id` fields; if upstream schema differs, inspect and update it rather than silently fuzzy-matching. Output defaults to `work/btf3_source_rows`, which must remain untracked if it contains outcomes or licensed source content.

Example after confirming config and split:

```sh
python training_data/lifecycle_v3/fetch_btf3_source_rows.py --config CONFIG --split SPLIT
```

The current environment could not fetch Hugging Face's API; no claim of row extraction or original settlement verification is made.

## Required per-event evidence ledger

For each event, keep **separate** entries for:
1. **Original target:** exact upstream question, identifier, original criteria, forecast reference, deadline, upstream outcome and explanation. Original outcome is a lead, not independently approved truth.
2. **Independent settlement:** primary source document, exact criterion-matching passage, date of public availability, resolved YES/NO determination, uncertainty/ambiguity, independent review decision, and content hash. If criteria are ambiguous, hold.
3. **Forecasting facts:** source URL, author/institution, published timestamp, independently proven archive capture timestamp, source bytes SHA256, dated claim, and checkpoint(s) where available.
4. **Expert/stakeholder predictions:** named author, role, relevant domain expertise, **contemporaneous** statement, explicit forecast if any, expressed confidence if any, arguments they *publicly gave* for the prediction, contrary considerations, dependencies/conflicts, original source passage/locator, capture time and SHA256.
5. **Decision-process reconstruction:** observable evidence selection, stated assumptions, conditional scenarios, causal mechanisms, policy/institutional constraints, possible incentives, and uncertainties. Label any analyst reconstruction as **AI-curator interpretation**, not the expert's actual private reasoning.
6. **Source dependence:** syndication, quotations, common authors, organizational interests and independent document groups. Avoid treating repeated coverage as independent votes.
7. **Checkpoint safety:** each fact and argument must have availability proof before the exact checkpoint; later resolution or later explanations are forbidden in forecasting inputs.
8. **Coverage review:** missing developments, disagreement, changes in expert positions, start-to-finish narrative, minimum three fully reviewed checkpoints; content-bind reviews and run existing release audits.

## Coding rules for expert opinions

- **Prediction vs preference:** support for a bill is not a prediction that it passes.
- **Stated reasons vs invented reasoning:** quote or briefly paraphrase only public, attributable arguments; never fabricate hidden thought processes.
- **Numerical estimates:** retain only probabilities explicitly stated by the original expert, with exact target and time. Do not convert phrases like 'likely' into a fabricated percentage.
- **Direct crowd consensus vs AI synthesis:** an AI-weighted summary is not observed crowd data.
- **Competing perspectives:** include substantive reasons against a forecast, including relevant experts who disagree; do not count stakeholders as independent experts by default.
- **Historical constraints:** if the source was archived later than the checkpoint, it is not automatically available earlier, regardless of its claimed publication date.

## First candidate

`btf3:bc22ea66-ffbb-5ada-b4f3-bcb1d807a21a` has a reviewed May 8 farm-bill expert argument in `reviewed_opinion_specs.json`. That argument mentions Senate coalition constraints, but it contains no numeric probability or guaranteed legislative outcome. Retrieve exact BTF-3 row and criterion before adjudicating settlement. Review other sources for competing perspectives and reconstruct the full timeline; do not promote based on this one opinion.

## Promotion gate

No training approval or teacher generation until the original event target, independent label, source provenance, full-period review, >=3 complete checkpoints, and audit checks all pass. Preserve the current 2-event / 10-record approved pilot. No new model spending was authorized or used by this workflow.
