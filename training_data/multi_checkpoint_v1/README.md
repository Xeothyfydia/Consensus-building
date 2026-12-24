# Multi-checkpoint timeline dataset (in progress)

Each event gets a dated timeline of material changes and 3 to 5 checkpoints. At a checkpoint the model sees only the question, the rules, a short background pinned before the first checkpoint, the timeline entries whose source is at least 24 hours older than the checkpoint, and the crowd probability at that time. It outputs a log-odds shift to the crowd probability, scored by Brier against the outcome (same target as the scalar-head LoRA).

Full design: https://claude.ai/artifact/1VeP3KV6qLBZYiGQmmUR4x

Fixed so far (Dec 1 2026):
- Prompt cap: 2,048 Qwen2.5 tokens per checkpoint (about 25 timeline entries).
- Checkpoints at 10/30/50/70/90% of [max(market open, decisive bound - 180 d), decisive bound - 1 d], snapped to 00:00 UTC, at least 7 days apart, minimum 3 per event, window at least 42 days.
- Crowd value: last daily price at or before the checkpoint, at most 7 days old; Kalshi uses the bid/ask midpoint and drops spreads above 0.10.
- Timelines are built forward from daily Wikipedia revision diffs, with archived news only to fill gaps.
- Events come from the verified single-cutoff set and keep their family's split. The single-cutoff splits, validation and epoch-2 sets are not changed.

Files:
- `candidate_screen_train.json`: every train event with a Kalshi, Polymarket or Manifold crowd source, its window and rule-placed checkpoints. Built by `screen_multi_checkpoint_candidates.py` (raw API responses cached under `work/multi_checkpoint/price_cache/`). 295 of 446 are eligible.
- `pilot_events.json`: 30 pilot events (20 political, 10 nonpolitical), at most 2 per family, 146 checkpoints, with Wikipedia anchor articles.
- `fetch_wiki_revision_diffs.py` (repo root): run where Wikipedia is reachable; writes daily revision sentence diffs to `work/multi_checkpoint/wiki_diffs/`.

No outcome labels are stored in this folder yet.

## Pilot build (Dec 1 2026)

`build_multi_checkpoint_pilot.py` turns the pulled revision diffs (`work/multi_checkpoint/wiki_diffs/`, fetched on the JupyterLab server) into `pilot/timelines.jsonl`, `pilot/checkpoints.jsonl` and `pilot/leak_audit_DO_NOT_PROMPT.json`. Timeline entries are sentences Wikipedia editors added, kept verbatim and dated by the revision that added them; no model rewrites them.

Filters: boilerplate/list sections, entries under 8 words, cosmetic rewordings, sentences reverted by the next daily revision, near-duplicates of earlier entries, hindsight wording ("ultimately", "eventually", "later revealed"), and sentences stating a past fact dated after their revision.

Result: 1,149 entries over 146 checkpoints; prompts median 471 and max 2,010 estimated tokens (cap 2,048, 20 checkpoints trimmed). 14 of 30 events (12 political, 2 nonpolitical) have at least 5 entries at their median checkpoint; 68 of 146 checkpoints have 5 or more. Thin events: House races (candidate info sits in tables/templates the parser drops), low-traffic pages (ceasefire, NATO summit, SCOTUS case, national emergency), a failed search anchor (Florida Amendment 3), and most central-bank/market events, which need official releases rather than Wikipedia.

Token counts use a chars/3.6 estimate; pass `--tokenizer path/to/tokenizer.json` for exact Qwen2.5 counts.

### Round 2 (Dec 1 2026)

Ten thin events were re-fetched (`pilot_round2_anchors.json`, output `work/multi_checkpoint/wiki_diffs_r2/`, which replaces round 1 for those events). The fetcher now keeps subsections under a section filter, flattens wikitable rows (polls, ratings, candidates) and prefixes short list items and table rows with their headings. One search anchor resolved to an unrelated page (Iran war ceasefire for the Russia-Ukraine ceasefire question) and is excluded via `exclude_titles`.

Result: 1,374 entries; 18 of 30 events (16 political, 2 nonpolitical) have at least 5 entries at their median checkpoint; 83 of 146 checkpoints have 5 or more; prompts median 504, max 2,013 estimated tokens. Still thin: Russia-Ukraine ceasefire, SCOTUS mail ballots, Florida Amendment 3, NATO summit (early checkpoints), and all central-bank, oil, Tesla and METR events. Known parser gaps: poll rows lose their candidate header, and race ratings inside templates (e.g. Tossup) are dropped.

## Full build (Dec 2 2026)

`make_multi_checkpoint_anchors.py` writes `full_anchors.json`: Wikipedia anchors for 363 of the 433 eligible events across all three splits (233 train, 61 validation, 69 test). The other 70, mostly central-bank and data-release questions, have no useful Wikipedia page and are listed under `no_anchor_events`; they need official-release timelines. The diffs were pulled on the JupyterLab server into `work/multi_checkpoint/wiki_diffs_v2/` (`work/` is gitignored, so they were pushed with `git add -f`). `python3 build_multi_checkpoint_pilot.py --set full` writes `full/` (about 2 minutes). `family_domains.json` tags every family political or nonpolitical.

Parser and filter fixes found by spot-checking the first full build:
- Race ratings written as `{{USRaceRating|Lean|D|flip}}` were dropped (all 507 rating rows had no rating); they now read "Ranking: Lean D (flip)".
- Sentences were split after "U.S.", "Jr." and initials; 321 entries ended mid-sentence.
- The cosmetic-reword and near-duplicate filters compared table rows as text, so a rating change (Lean R to Tossup) or a new poll from the same pollster looked like a reword and was dropped. Table rows are now the same fact only when every value except the "As of" date matches, ignoring column-header renames.
- Wikitable leftovers (image sizes, stray cell pipes, debate attendance letters) are removed.

Result: 38,776 entries over 1,778 checkpoints; prompts median 867 and max 2,014 estimated tokens. An event counts as usable when at least 3 of its checkpoints show 5 or more entries:

| Split / domain | Usable events | Families | Checkpoints |
|---|---|---|---|
| train political | 161 of 215 | 16 | 795 |
| train nonpolitical | 9 of 18 | 9 | 43 |
| validation political | 54 of 61 | 6 | 269 |
| test political | 37 of 52 | 19 | 180 |
| test nonpolitical | 10 of 17 | 10 | 48 |
| total | 271 of 363 | | 1,335 |

Validation has no anchored nonpolitical event (its one nonpolitical eligible event is a data release). Known limits: when a page or district section first appears, all its facts share that first day, so early checkpoints of some House races are empty; old polls added late carry their own poll date but the later revision date; some header-only table rows remain.

## Official-release timelines for nonpolitical events (Dec 2 2026)

Most nonpolitical events (central-bank decisions, CPI, PCE, payrolls) have no useful Wikipedia page. `fetch_official_releases.py` writes dated, verbatim sentences from official releases to `official/<source>.jsonl` (URL and sha256 per release):

- `fed`: FOMC statements, policy sentences from FOMC minutes, and rate-view sentences from Board members' speeches (federalreserve.gov; the cloud can reach it).
- `bls`: CPI, PPI, Employment Situation and JOLTS release text via Internet Archive captures of `bls.gov/news.release/archives/`, which keep the first-print numbers; dated 8:30 ET (JOLTS 10:00) on the day in the file name.
- `bea`: Personal Income and Outlays releases (PCE price lines) via the Internet Archive, dated by the embargo line.
- `bis`: central bankers' speeches on bis.org, up to 4 rate-view sentences each; dated by the latest of BIS posting day, speech date and the page's slug date.

`bls`, `bea` and `bis` need a machine that reaches web.archive.org and bis.org (the JupyterLab server). `official_sources.json` maps families to sources, release kinds and a byline regex; the builder merges these sentences into those events (including events with no Wikipedia anchor) under the same 24-hour lag, hindsight, future-date and near-duplicate filters.

Result: train nonpolitical events with at least 3 checkpoints of 5+ entries went from 9 to 54 (36 families), test nonpolitical from 10 to 13; 320 usable events and 1,553 usable checkpoints overall. Still thin: Reserve Bank of New Zealand, Bank of Mexico, Bank of Israel and Banco Central do Brasil (few speeches on BIS), Rocket Lab, Lemonade, China oil inventories, gasoline and crypto price questions. Validation has a single nonpolitical event.

## Validation extension: nonpolitical events from new families (Dec 3 2026)

The single-cutoff validation questions in nonpolitical domains are mostly weekly markets that are too short to carry checkpoints. `find_validation_extension.py` adds long-running Polymarket events on subjects that have no family in any split (space launches, AI model releases, IPOs, mergers, game releases, prizes, two central-bank decisions). These events are used only in the multi-checkpoint validation split; the single-cutoff train/validation/test sets and the epoch-2 follow-up set are unchanged.

- One market per event: the one whose crowd price at the middle checkpoint is nearest 0.5.
- The decisive bound is the earlier of the market's end date and close time, moved back to the first day from which every daily price stays at or below 0.03 or at or above 0.97.
- `validation_extension.json` holds the events (anchors, checkpoints, resolution rules). Outcomes are in `validation_extension_labels_DO_NOT_PROMPT.json` and must never go into a prompt.
- Wikipedia diffs for the anchors were fetched on the server into `work/multi_checkpoint/wiki_diffs_v2`; the builder appends these events with `--set full`.

Result: 26 events from 26 families were built and 18 are usable (at least 3 checkpoints with 5+ entries), so validation nonpolitical went from 1 usable event to 18 usable events in 18 families, with 78 checkpoints with 5+ entries. 7 of the 18 resolved Yes; crowd Brier on those 78 checkpoints is 0.1317. Not usable because their Wikipedia pages say little before the market ends: DeepSeek V4, Kimi K3, US bank failures, Glencore and Rio Tinto, Bank of Russia April decision, Veo 4, Apple TV hardware, Meta Mango. Usable events overall: 338 (train 216, validation 72, test 50).

## Train expansion: events chosen for busy Wikipedia pages (Dec 3 2026)

What predicts enough checkpoints: in the Dec 3 build, events whose anchor page gained text on 5 or more days before the middle checkpoint were usable (3+ checkpoints with 5+ entries) 93% of the time; with 8 or more days, 98%. Pages that are created or start changing only near resolution rarely qualify.

`find_expansion_events.py` takes long-running Polymarket events (open 60+ days; no sports, weather, crypto-price or tweet-count markets) on subjects with busy pages: national and state elections, award seasons and contests, wars and policy, central-bank decisions (BIS speeches), and companies with active pages. Same bound, window, checkpoint and one-market-per-event rules as the validation extension; at most 3 events per family. New families go to train; events whose subject already has a train family join it; events whose family is in validation or test are skipped, so the evaluation sets are unchanged. Events are in `expansion_events.json`, outcomes in `expansion_labels_DO_NOT_PROMPT.json`.

`fetch_wiki_revision_diffs.py --min-edit-days 5` screens each event's page history (revision sizes only) before downloading text and writes events that fail to `work/multi_checkpoint/wiki_screen_failed/`.

Result: 84 events (45 new families). 56 have Wikipedia anchors: 42 passed the screen and 39 of those are usable (93%, as predicted); 14 failed it (for example, the 98th Academy Awards page was a redirect until the January nominations). Of 28 central-bank events, 8 are usable from BIS speeches; Brazil, Russia, Mexico and Colombia have no BIS speeches, so they have no entries. The Fed-chair event failed the Wikipedia screen but is usable from Fed releases. In total 48 new usable events with 212 checkpoints with 5+ entries. Train usable events: nonpolitical 54 -> 82 (53 families), political 162 -> 182. Usable events overall: 386 (train 264, validation 72, test 50).

## Category balance across splits (Dec 3 2026)

Every family has one of 8 categories (`family_categories.json`, rules in `balance_splits.py`): elections, central banks, macro data, markets and commodities, companies and technology, geopolitics, government and politics, culture and awards. Before balancing, validation was 58% companies/tech and test 53% elections, and neither had macro-data or market families.

Two more expansion batches (`find_expansion_events.py --batch2`, `--batch3`) added events in the short categories: central-bank decisions with good BIS coverage, GDP releases (US, UK, Germany, euro area, Japan, South Korea, Brazil), market questions, policy and geopolitics, song contests and awards, plus a few elections for train. Their new families start as `unassigned`; `balance_splits.py --write` then gives each usable flexible family to the split furthest below the pooled share of its category (train about half the families, validation and test a quarter each). It uses only the category, the subject group and whether the timeline is usable, never outcomes or model results. Rules that keep earlier results valid:
- single-cutoff families never move;
- validation-extension families may only stay in validation or move to train;
- expansion batch 1 (already scored as train rows by other threads) stays in train;
- a family assigned in an earlier round stays put (`"balanced": true`);
- families in a subject group (Tesla, OpenAI, a given central bank, ...) follow that group's fixed split when it has one.
All moves are in `split_moves.json` (38 moves over rounds 2 and 3).

Usable families by category (share of the split):

| category | train | validation | test |
|---|---|---|---|
| central banks | 20 (19%) | 2 (6%) | 2 (4%) |
| companies and tech | 22 (21%) | 8 (25%) | 12 (26%) |
| culture and awards | 6 (6%) | 3 (9%) | 1 (2%) |
| elections | 20 (19%) | 4 (12%) | 18 (38%) |
| geopolitics | 6 (6%) | 2 (6%) | 3 (6%) |
| government and politics | 7 (7%) | 3 (9%) | 2 (4%) |
| macro data | 17 (16%) | 7 (22%) | 6 (13%) |
| markets and commodities | 6 (6%) | 3 (9%) | 3 (6%) |
| total | 104 | 32 | 47 |

Remaining gaps: test keeps 18 election families from the single-cutoff split; validation and test have few central-bank families because the banks with good BIS speech coverage are used up (others need press-release scrapers). By checkpoints, elections dominate every split (51% / 41% / 55%) because a few election families (US midterms, Brazil, Canada) have many events; family-weighted reporting corrects for this. OpenAI subjects already sat in validation and test before balancing and now span all three splits.
Usable events: train 286, validation 88, test 66 (440 total).

### December 2026 training expansion

The full build now contains **3,013 checkpoints across 622 events**. This pass added 217 checkpoints on 45 previously unbuilt training events. Forty-four already appeared in project screening or expansion manifests. The additional 2024 US presidential market has four timestamped YES quotes from an archived Polymarket CLOB series. Only one sibling contract was available in that archive. Its manifest documents the selection limitation and marks the event for historical training only.

| Measure | Before | After |
| --- | ---: | ---: |
| Stored checkpoints | 2,796 | 3,013 |
| Events with at least three checkpoints showing five or more timeline entries | 443 | 489 |
| Checkpoints with five or more entries on those events | 1,909 | 2,124 |

Of the 217 additions, 210 have at least five retained entries themselves. Five existing Bank of Russia April training checkpoints gained dated evidence and now meet the five-entry threshold. Existing validation and test checkpoint records compare equal to the previous build. No families moved splits in this pass.

The checkpoint-specific evidence file contains 612 evidence items across 222 checkpoint records, including repeated use of a release while it was still available at successive checkpoints. Each record cites the publication, the publication timestamp and the observation or reference period. The builder checks that the publication predates the crowd quote and that 24 hours have elapsed by the checkpoint. The timeline retains its existing 24-hour publication lag. Transcribed source rows carry a SHA-256 hash of their curated text. Historical examples require model-specific training cutoff checks before any closed-book evaluation.

The separate pending market-history inventory contains 160 further Kalshi parent events with sufficiently long listing windows. Historical quote retrieval returned HTTP 503 during collection. These candidates contribute zero checkpoints until historical prices, contract identity, spacing, pre-resolution bounds and dated evidence can be verified.
