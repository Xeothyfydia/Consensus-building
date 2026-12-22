# Poll source verification

Run `python3 verify.py > /tmp/poll-results.jsonl` from this directory with Python 3.11+, curl and Poppler (pdfinfo and pdftotext). Compare with `diff -u results.jsonl /tmp/poll-results.jsonl`. Use `--cached` to reuse local downloads under /tmp/polls6. Pages may change. Each result preserves the line number, URL and value of polls2/facts.jsonl. Details give the independently extracted percentage and publication date. Only direct facts were checked.

All 34 reported values, local publication dates and next-day noon UTC bounds agree. 29 matched and five are partial because the observed document version postdates the bound. A mismatch means a different percentage, unit, date or bound. Unavailable means fetch or extraction failed. These checks use publisher metadata and current copies. They cannot establish the exact time a figure first appeared online.

- For Novus, the linked archive page supplies datePublished. The PDF supplies the report date, Diagram 1 and the Social Democrats paragraph. Archive pages can change independently of the PDF. Line 3's cited March PDF was created March 23. The earlier unnumbered report carries the same percentage and a March 19 modification timestamp, but its public availability on March 20 remains uncertain.
- Curia figures use National in the party support table. Only a calendar date is shown.
- The Poll Bludger is a secondary source for Victoria. Each statewide Coalition primary figure was checked in context, including posts reporting multiple polls. Lines 20, 22, 25 and 28 have edits after the bound. The last three also encode the number in the URL. The edits may concern unrelated material. Line 17 describes rolling averages and line 25's headline resolves an awkward wording in the text.
- El País reports 40dB estimated PP shares. Line 32 uses “los populares” and line 34 uses the second of two percentages in a reported decline.

These are vote shares across differing methods. Dates refer to reporting, which may follow fieldwork. No seat or winner inference was tested.
