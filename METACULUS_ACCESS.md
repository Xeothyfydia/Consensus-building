# Metaculus authenticated access test — 17 November 2026

The supplied API key successfully authenticates. It is not saved in source files, collected payloads, repository files or application logs. The collector reads `METACULUS_API_KEY` from its environment and sends it only in the HTTPS Authorization header to Metaculus. Do not put the key in shell history or committed configuration.

## Results

17 authenticated API requests were made in this session: one credential test, one initial post request, one general-comment request, seven requests for posts with `with_cp=true&include_cp_history=true`, and seven staff-comment requests. The initial successful post was deliberately requested again with documented history parameters.

All seven workset posts returned HTTP 200. The community aggregation histories and latest forecasts remained null. General comments returned HTTP 403; that request was not retried. The official documentation permits the `author_is_staff=true` comment filter for restricted accounts, and all seven such requests returned HTTP 200. This behavior is consistent with restricted data access, but account tier was not independently queried.

The staff responses contain five comments: four created after the historical forecast cutoff and one created before it. The earlier Houthi comment discusses question editing and criteria, rather than an analyst forecast with supporting reasons. None supplies a newly verified historical analyst prediction. Returned pagination links indicate additional pages; those were not followed. Counts describe only the retrieved first pages, not all available comments.

Raw authenticated responses are quarantined under ignored `work/metaculus_authenticated/` because they contain current resolutions and later edits. Only response provenance, field availability and cutoff-screened comment metadata are committed. No raw response is admitted to model packets. Even an old comment with no reported edit time still needs independent historical wording verification.

## Quota and repeat use

`data/acquisition/metaculus_request_ledger.json` records attempts, including failures. The user reports a 1,000-request daily quota. The collector enforces a conservative local safety cap of 100 attempts per UTC date; it cannot count requests made by other clients or guarantee the provider uses UTC for resets. It stops on HTTP 401, 403 or 429. The initial forbidden general-comment attempt and the later documented staff-only collection are recorded separately.

Run `collect_metaculus.py` with the key supplied securely in its process environment. Each run currently starts a new bounded collection, not a pagination crawl. Do not repeatedly rerun it expecting null histories to become available. Broader histories and general analyst comments require appropriate Metaculus account/project access; additional quota does not grant that access.

Documentation: https://www.metaculus.com/api/

The historical forecasting experiment remains blocked on evidence coverage. No model calls or paid services were used in this access test.
