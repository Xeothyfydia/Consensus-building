"""Verify the negotiations referendum with a signed commission count."""
from verify_diverse_elections import historical, cached_fetch
from curate_simple_event_verification import admit, acquired
from verify_simple_forecasting_events import BASE, rows, check_source

REPORT = 'https://assets.ctfassets.net/8k0h54kbe6bj/79iCOCyZXCBCCV8k6jz0QG/5ef76afbf75aebefad481fdc853f5ae3/0ae957db-7952-4e0b-bfbc-5992a7fdcbb4.pdf'

def verify():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key'] == 'metaculus:43822')
    source, _ = historical('2026 Icelandic European Union membership negotiations referendum', original['forecast_as_of_utc'])
    source['support_quotes'] = [
        'A \'\'\'referendum on the resumption of European Union membership\'\'\' negotiations is due to be held in [[Iceland]] on 29 August 2026.',
        'Iceland [[Accession of Iceland to the European Union|applied to join]] the [[European Union|EU]] in 2009, but negotiations have been suspended since 2013.',
        'Following the [[2024 Icelandic parliamentary election]], the [[Social Democratic Alliance]], [[Viðreisn]] and [[People\'s Party (Iceland)|People\'s Party]] formed a new coalition government, which agreed to hold a referendum on resuming negotiations on EU membership by 2027.',
        'On 28 May 2026, the Althing approved the proposal to hold the referendum.',
        "Á Ísland að hefja á ný aðildarviðræður við Evrópusambandið?",
        "(Should negotiations on Iceland's membership in the European Union start again?)",
        '{{lang|is|Já.}}<br/>(Yes.)', '{{lang|is|Nei.}}<br/>(No.)',
    ]
    check_source(source, original['forecast_as_of_utc'])
    cached_fetch(REPORT, 'official_outcome')
    outcome = acquired(REPORT, ['Kosningaskýrsla landskjörstjórnar', 'Þjóðaratkvæðagreiðsla 29. ágúst 2026', 'Fjöldi atkvæða greidd Já 105.338 47,2%', 'Fjöldi atkvæða greidd Nei 118.047 52,8%', 'Fjöldi gildra atkvæða 223.385 99,3%', 'Í Reykjavík, 22. september 2026', 'Kristín Edwald (sign.)'])
    check_source(outcome)
    assert 105338 + 118047 == 223385 and 118047 > 105338
    claims = [
        dict(text='The pinned pre-July-5 overview schedules Iceland’s referendum on resuming EU membership negotiations for August 29, 2026. It records Iceland applying in 2009 and negotiations being suspended since 2013. Following the 2024 election, the Social Democratic Alliance, Viðreisn and People’s Party formed a government agreeing to a referendum by 2027; the overview records Althing approval of the referendum proposal on May 28, 2026.', source_ids=[source['source_id']]),
        dict(text='The historical overview gives the proposed question as “Á Ísland að hefja á ný aðildarviðræður við Evrópusambandið?”—whether negotiations on Iceland’s EU membership should start again—with Já (Yes) and Nei (No) as choices. Reopening negotiations is distinct from actually joining the EU, adopting the euro, or merely supporting the holding of a referendum. The frozen question resolves on whether Já receives the most votes; no membership-opinion poll is substituted for that outcome or for the stored Metaculus probability.', source_ids=[source['source_id']]),
    ]
    return admit(original['event_key'], [source], claims, [outcome], '2026-08-29T00:00:00Z',
        'The original criterion asks whether Já receives the most votes in the 2026 negotiations referendum. The signed commission report identifies that exact August 29 referendum and separately counts Já and Nei, directly addressing the target.',
        'The electoral-commission report signed in Reykjavík on September 22 records Já 105,338 (47.2%) and Nei 118,047 (52.8%), totaling 223,385 valid votes. Nei has more votes, supporting the original No label. Dots in the Icelandic counts are thousands separators. No numerical outcome is exposed in model inputs.',
        'A pinned pre-forecast revision establishes accession history, government proposal, parliamentary approval, referendum schedule and ballot polarity. The current dataset narrative is replaced by only these dated claims.',
        limits=['Background is a dated secondary overview, not an exhaustive campaign/polling dossier.', 'The commission report is a signed primary document served from its public content CDN, discovered through the referendum overview; the current island.is commission landing page returned HTTP 403 and was not bypassed.', 'The report’s September 22 signature date is distinguished from the August 29 vote. No exact first public result-announcement time is claimed.', 'Original crowd observation is June 25 while forecast date is July 5; no fresh probability is invented.'], context_level='historical_referendum_context', label_evidence_kind='primary_document')

if __name__ == '__main__':
    verify()
