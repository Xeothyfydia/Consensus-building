"""A nuclear explosion is distinct from missile tests and later seismicity."""
from verify_diverse_elections import historical,cached_fetch
from verify_simple_forecasting_events import BASE,rows,check_source
from curate_simple_event_verification import acquired,admit

def verify():
    original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']=='metaculus:44193')
    background,_=historical('2017 North Korean nuclear test',original['forecast_as_of_utc'])
    background['support_quotes']=['North Korea conducted its sixth (and most recent to date) [[Nuclear weapons testing|nuclear test]] on 3 September 2017','[[Punggye-ri Nuclear Test Site]], [[Kilju County]]','The [[United States Geological Survey]] reported an earthquake of 6.3 magnitude not far from North Korea\'s Punggye-ri nuclear test site.']
    check_source(background,original['forecast_as_of_utc'])
    guardian='https://www.theguardian.com/world/2026/sep/10/north-korea-has-built-new-uranium-facility-to-expand-nuclear-arsenal-un-agency-says'
    cnn='https://kesq.com/cnn-other/2026/09/17/scientists-detect-shocking-increase-in-seismic-activity-at-north-korea-nuclear-test-site/'
    cached_fetch(guardian,'credible_outcome');cached_fetch(cnn,'credible_outcome')
    one=acquired(guardian,['10 Sep 2026','2017, the year it last tested a nuclear weapon'])
    two=acquired(cnn,['September 17, 2026','country’s final and most powerful test in 2017.','North Korea conducted six underground tests between 2006 and 2017'])
    for source in [one,two]:check_source(source)
    claims=[dict(text='The pinned pre-July-19 historical overview identifies North Korea’s September 3, 2017 test at Punggye-ri as its sixth and latest test as of that revision. It records a USGS seismic observation associated with that historical event. These facts establish prior testing history, not the outcome of the still-open July–August 2026 window. No weapon-design or yield inference is included.',source_ids=[background['source_id']]),dict(text='The frozen question asks whether North Korea conducts a nuclear test after June 30 and before September 1, 2026, according to credible sources. A missile flight, an announcement of readiness, construction or restoration at a test site, an earthquake or a retrospective study of earlier explosions is not by itself a newly conducted nuclear test. The historical absence of a newer test does not guarantee that the future window remains test-free.',source_ids=[background['source_id']])]
    return admit(original['event_key'],[background],claims,[one,two],'2026-09-01T00:00:00Z',
        'The original criterion explicitly accepts credible sources and concerns a new nuclear test in July–August. Two September reports still identify the latest test as occurring in 2017, distinct from missile activity and later seismic effects.',
        'September reporting still dates the latest test to 2017. The later CNN report also describes the six-test historical sequence and research on subsequent earthquakes. Together the two reports support the original No label for the July–August 2026 target. This is a publicly reported test-history finding, not a guarantee about every undetected clandestine activity.',
        'Pinned pre-forecast test history and the distinction between a nuclear test and other activity establish context without including September reporting in the input.',
        limits=['Credible-reporting evidence, not native Metaculus API verification or an independent seismic-monitoring audit.', 'Missile tests and earthquakes discussed in the outcome reports are not counted as nuclear detonations.', 'Historical context rather than a complete July 2026 intelligence or diplomatic dossier.', 'The original public crowd probability and observation date remain unchanged.'],context_level='historical_nuclear_testing_context',label_evidence_kind='credible_reporting')

if __name__=='__main__':verify()
