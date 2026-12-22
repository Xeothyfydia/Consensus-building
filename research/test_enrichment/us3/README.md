# US third pass

There are 21 observations across five existing events. Nineteen checkpoints have at least one eligible record. The counts below apply the strict pre-quote rule and the 24-hour checkpoint lag. Publication bounds use noon UTC the day after the source date, or after the Montana modification date. Periods represent release dates except for the Clerk's dated roster. Run `python -B build.py` here to rebuild the records. This uses reviewed excerpts and URLs, without re-fetching the pages.

| Event | Cumulative observations | Limit |
|---|---|---|
| North Carolina Supreme Court | 3, 4, 5, 7 | Pollsters, samples and precision differ. May's 41.3% was rounded in a secondary table. |
| Maryland Question 3 | 0, 2, 3, 3 | Distinct surveys, with differences in sponsorship and wording. UMBC's first plain-language question is used. |
| Missouri Proposition A | 2, 2, 2, 2 | Both precede the first quote. March measured support for the map. September used ballot language. |
| Montana Supreme Court | 0, 2, 2, 2 | One report on contributions from within Montana to two candidates. Figures exclude out-of-state sums and reporting may lag. |
| US House petition 27 | 4, 7, 7, 7, 7 | The official roster gives signing dates, not separately archived daily copies. |

The Clerk lists consecutive signature numbers by date on the petition for H.Res. 1430. Each observation is the last printed serial on a date, with no extrapolation on days lacking entries. House Rule XV clause 2(b), House Manual p. 722, requires that cumulative lists be available for public inspection daily. The next-day bound uses that disclosure requirement. Subsequent removals or corrections cannot be independently ruled out. Exclude the petition if contemporaneously captured copies are required. The saved date and serial pairs are limited to the pre-cutoff period. The petition should not be confused with the earlier 2025 effort.

Some Maryland, North Carolina and Missouri polls were also mentioned in historical Wikipedia timelines. Here the releases were verified directly. Deduplicate when combining with any existing poll text and preserve original precision. Evidence coverage does not establish new information relative to a separate text corpus.

## Exclusions

* Navajo Nation presidency. The prior timeline identified a July primary, but no consistent series of contemporaneous general-election measures was verified. No primary results were imported.
* Jim Jordan leadership bid. The pre-cutoff historical timeline supplied no dated support counts. National voting-intention polls would not measure conference support.
* Ilhan Omar resignation. The Clerk's January 6 and January 15 roll call XML records identify Omar. Participation in unrelated votes and the roll numbers are insufficient evidence of resignation plans.
* A later North Carolina poll did not clear both lags. Several High Point PDFs were inaccessible. No further SLU Missouri release or second comparable Montana fundraising observation was verified before the final quote.
