"""Measles question: digest-bound historical CDC counter plus dated MMWR."""
from urllib.parse import urlencode
from verify_simple_forecasting_events import ROOT,BASE,rows,check_source
from verify_diverse_elections import cached_fetch,exact_native
from curate_simple_event_verification import acquired,admit
from curate_diverse_event_verification import dated_document

def verify():
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if 'at least 5000 measles' in r['question'])
 cdx='https://web.archive.org/cdx/search/cdx?'+urlencode(dict(url='www.cdc.gov/measles/data-research/index.html',output='json',filter='statuscode:200',**{'from':'20260901','to':'20260926','limit':-1}))
 metadata=cached_fetch(cdx,'historical_counter_discovery')
 url='https://www.cdc.gov/measles/data-research/index.html';capture='20260926233602';replay=f'https://web.archive.org/web/{capture}id_/{url}'
 record=cached_fetch(replay,'archived_pre_forecast_background')
 a=acquired(replay,['As of September 24, 2026, 3,659 confirmed','95% of confirmed cases (3,478 of 3,659) are outbreak-associated','only includes confirmed cases jurisdictions have notified to CDC','92.4% in the 2025–2026 school year'])
 a.update(source_url=url,archive_url=replay,replay_final_url=record['final_url'],availability_kind='cdx_bound_capture',capture_timestamp=capture,cdx_payload_file=metadata['payload_file'],cdx_payload_sha256=metadata['payload_sha256'])
 b=dated_document('https://www.cdc.gov/mmwr/volumes/75/wr/pdfs/mm7533a1-H.pdf',['August 27, 2026','997 cases','reporting delays','October 2025–March 2026'],'August 27, 2026','2026-08-28T00:00:00Z','CDC MMWR volume 75 issue 33 pp516–521, August 27, 2026, fixed article PDF')
 for source in [a,b]:check_source(source,original['forecast_as_of_utc'])
 claims=[dict(text='The CDC counter captured on September 26 reported 3,659 confirmed US measles cases in 2026 as of September 24, below this question’s 5,000 threshold. It described 95% of those cases as outbreak-associated and stated that only confirmed cases notified to CDC were included. The page also reported kindergarten MMR coverage of 92.4% for the 2025–2026 school year. The capture predates the September 27 forecast; no later counter update is used in this input.',source_ids=[a['source_id']]),dict(text='The August 27, 2026 MMWR described South Carolina’s October 2025–March 2026 outbreak, including 997 reported cases and the difficulty of estimating transmission from data affected by reporting delays. That outbreak spans two calendar years and is not a national 2026 total. The report provides a reason why recent provisional trends may be misleading; nowcast estimates and unreported state-level cases are not substituted for the CDC-confirmed counter required by the contract.',source_ids=[b['source_id']])]
 outcome,m=exact_native(original)
 return admit(original['event_key'],[a,b],claims,[outcome],'2026-11-06T00:00:00Z','The exact condition, threshold question and full frozen criteria match at least 5,000 CDC-reported confirmed human measles cases in US territory in calendar 2026. State reports or modelled estimates alone do not qualify.','The exact contract is closed and UMA-resolved Yes, finalized November 6, agreeing with the dataset label. The historical counter capture was still below threshold before the forecast. A full-year threshold event can resolve Yes before year-end after the threshold is met.','An actual pre-forecast CDC counter snapshot supplies the near-forecast count, case definition and outbreak/vaccination context. A pre-forecast primary MMWR provides transmission/reporting context. Replay bytes must match both local SHA256 and the independent CDX SHA1 digest.',limits=['Native-platform settlement is verified, not an independent reconstruction of the exact first moment CDC crossed 5,000.','The November 6 bound is the settlement day, not an asserted timestamp of first threshold crossing.','The historical CDC page explicitly describes counts as preliminary and subject to change; no later revisions are inserted into the input.'],context_level='archived_public_health_counter_and_primary_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':verify()
