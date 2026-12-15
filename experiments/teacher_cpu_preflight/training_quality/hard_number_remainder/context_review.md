# Independent review of batches 56 and 57

All 119 checkpoint IDs across 31 events matched the expanded training inventory and the frozen prompts. All source quotes and values matched the originals. All four strict comparisons passed per ID using the recorded date proxies. No exact number duplicates surfaced. These are nine distinct observations shared across checkpoints. Repetition does not increase the number of independent sources.

I recommend withholding all 119 from direct hard-number integration under a conservative relevance standard. The following are review judgments, separate from transcription and date checks. The source material remains available as historical context.

| IDs | Reason |
|---:|---|
| 101 | Statewide returns combine many districts and different local contests. They cannot establish the named district's partisan baseline. |
| 5 | National House popular votes provide broad partisan context. A majority requires seats, and the row supplies no seat counts. |
| 8 | The all-vessel count and container share are new, but the prompt already gives the same year's exact 5,847 container transits. Treat the mix as overlapping historical context. Do not multiply rounded inputs to infer a second count. |
| 5 | Anthropic's vendor-reported GDPval-AA lead over one competitor measures knowledge work. The rules use Text Arena Overall rank with style control off. |

## Verification scope

The Clerk's report cover dates publication to March 10, 2025 in Washington. The March 19 PDF modification time is a file timestamp only. The script verifies the recapitulation header, geography, row and column values, and sum including minor parties and write-ins. Both PDFs matched candidate SHA-256 hashes. UNCTAD's publication listing links the PDF and dates it February 22, 2024. Page 5 distinguishes vessel share from gross tonnage. Anthropic's live announcement shows February 5, 2026 and the quoted comparison. The page also reports a later correction to a different benchmark. Both publisher days use noon UTC the next day as a conservative bound.

No independent pre-cutoff archive captures were established. The availability checks compare proxies and cannot prove historical availability of these exact versions. The prompt scan checks all messages for comma-normalized values and common Suez variants. It cannot rule out every paraphrase or rounded equivalent. No outcome fields, derived features or split changes enter the review.

## Reproduction

Use Python 3.11+, curl and Poppler from this directory. Supply the canonical file from a clone containing the expanded commit. An empty cache downloads the originals. Reuse that directory for offline replay. Source or input mismatches abort before writing output. A changed live page may require fresh review.

```sh
cache=$(mktemp -d)
git -C /path/to/expanded-clone show c71f2357ad7a64c907a6acd42aecec8f83bb66ed:training_data/multi_checkpoint_v1/full/checkpoints.jsonl > "$cache/checkpoints"
python verify_context.py "$cache/checkpoints" "$cache"
git diff --exit-code -- context_review.jsonl
```

Each row links to a one-based candidate line. The four decision codes correspond to the four limitations above. This audit is separate from the frozen training set.
