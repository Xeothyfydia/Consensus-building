# International and U.S. verification

All 31 observations matched values, units and date evidence on the 24 distinct cited resources and four supporting pages or documents. The independently calculated inclusion sets matched the stored supplement across 15 international and 19 U.S. checkpoints. No transcription or join discrepancy found. This checks reported observations, not underlying microdata. No forecast or outcome files were used.

Run `python -B fetch.py` then `python -B check.py > /tmp/checkpolitics/recheck.jsonl` here with Python 3.11+, assertions enabled, curl and Poppler. The temporary file numbers are the first corresponding line in the combined intl3 then us3 inputs, plus 100 for supporting links in proof fields. The result records source hashes, matched text or serial, date evidence and per-row eligibility count. Dynamic pages can change hashes. Review any failed text, date or header checks against the source before interpreting them. For PPIC, Ipsos and the Clerk the date and hash refer to different metadata where applicable, as detailed below.

## International

* PPIC questions 28 and 27 match in both the PDFs and accompanying HTML. The HTML publication times are 9 p.m. Pacific on May 27 and September 15, which fall on May 28 and September 16 UTC. The November ballot wording in the second question differs from May’s proposal. PDF Last-Modified headers are in December, and HTML edits are dated October 20 and November 3. Original content at the quotes cannot be proven from these pages. The recorded hashes cover PDFs.
* Toluna wave 4 says August. The server Last-Modified time of September 1 at 09:37:42 UTC matches the proxy but does not independently prove first public access. Wave 5 is dated September 14. First scenario percentages are for the national first round, not the primary.
* Serbia measures parliamentary support, an indirect proxy for leaving office. Bulgaria's 30% definite personal support and 41.4% ticket support use separate questions.
* Johannesburg reports municipal party intentions. The 10% likely-voter estimate uses July 8–31 interviews. Ipsos gives 14% in the first metro column for registered voters, with June–July interviews. Its chart PDF is dated September 4, matching the associated release, which was subsequently edited. These estimates cannot establish movement over time.

## U.S.

* North Carolina releases differ in method and precision. The May article spells Earls’s first name “Antia”. March 26 article metadata records an April 8 edit. The article still precedes the first eligible quote after this edit.
* Maryland’s September 24 report (40%) uses earlier interviews on September 8–10 than the September 22 report (28%) on September 10–13. Different sponsors, question wording and modes further limit comparison. The October 7 UMBC figure is the first plain-language question. Missouri’s March item asks about the map and September asks about Proposition A.
* Montana contributions are in-state only. September 29 modification metadata, four days after publication, supplies the availability date for both candidates.
* The Clerk’s H.Res. 1430 roster contains consecutive serials 1–216 for the seven checked dates. Its daily maxima agree. Rule XV clause 2(b) requires daily public inspection, which does not establish exact online publication or exclude later corrections. The recorded dates are signing dates. The roster hash is for the retrieved page, not historical daily snapshots.
