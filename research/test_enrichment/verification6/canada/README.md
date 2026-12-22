# Canada election source review

Lines 56–109 of elections/facts.jsonl link 54 observations to 21 Liaison Strategies and Léger releases. All 54 percentages and UTC publication days agree with the cited pages. Of these, 52 matched the stated qualifications and two are partial because the source uses inconsistent voter labels. No unavailable or numerically mismatched rows. The same party figure can serve several questions. The strict quote cutoff and 24-hour checkpoint lag reproduced all 44 eligible checkpoint IDs across the included events. No outcomes, forecasts or scores were used.

## Replay

Run these commands here with Python 3.11+, assertions enabled, curl, Poppler and English Tesseract.

```sh
python -B fetch.py
python -B check.py > /tmp/canada6/recheck.jsonl
python -B supporting.py
```

The first command caches the original releases by their first line number in /tmp/canada6. The second compares transcribed excerpts, series and numbers with each input, checks publication metadata and the noon UTC next-day bound, and replays inclusion against inventory and supplements. The third separately checks five supporting PDFs linked from the articles, including OCR of Toronto tables also reviewed visually. Reruns fail on unexpected excerpts or incomplete downloads. Review the wording before interpreting a failed assertion. Live pages can change hash without any poll revision.

In results.jsonl, line is one-based in elections/facts.jsonl. Details include actual fieldwork. Period is the publication day. The modified field records article metadata when available, and quotes_before_edit identifies eligible quotes preceding the observed edit. Matched means the present source supports the figure, day and reported measure. These checks cannot prove what a page contained at an earlier time.

## Qualifications

* **Lines 72–73, partial.** July Toronto reports Chow 49% and Bradford 40%. The introduction mentions decided and leaning voters. The numerical sentence says decided voters, and [table p. 2](https://press.liaisonstrategies.ca/content/files/2026/07/2026.07.06-Toronto-Tables.pdf) says “Decided voters only.” Inclusion of leaners is unclear. The table and dateline say July 6, while article metadata gives July 7 UTC. The stored date follows metadata. June Ottawa lines 70–71 similarly have a June 18 dateline and June 19 UTC posting.
* **Quebec May lines 87–91.** The May 20 Léger release was edited June 3, after the May 27 quotes for four May 31 checkpoints (lines 87, 88, 90 and 91). Its linked French report has May creation and modification metadata and confirms PQ 30%, PLQ 28% and CAQ 22%. No contemporaneous web snapshot was checked. Quebec voting shares are provincial, and PQ support is indirect for the premier question.
* Toronto fields vary, including Ford in March and Alexander in August. Ottawa’s May figures use the scenario including Tierney. The alternative has Sutcliffe at 42% rather than 37%. Comparisons can reflect candidate lists or differing treatment of undecided respondents. Alberta's 24% and 23% measure beginning the legal process for a referendum. Neither measures a direct vote to separate.
