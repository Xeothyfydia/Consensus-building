"""Distinguish military attack from sanctions, threats and private incidents."""
from verify_diverse_elections import historical
from verify_manifold_events import exact_manifold
from verify_simple_forecasting_events import BASE, rows, check_source
from curate_simple_event_verification import admit

def verify():
    original = next(r for r in rows(BASE/'event_inputs.jsonl') if r['event_key']=='manifold:0N8CI06Shc')
    background,_=historical('2026 United States fuel blockade on Cuba',original['forecast_as_of_utc'])
    background['support_quotes']=['Since January 2026, the [[United States]] has been imposing a fuel blockade on [[Cuba]], causing an ongoing fuel shortage and economic crisis in the latter.', 'Trump threatened potential military action towards multiple territories like [[Greenland crisis|Greenland]], Colombia, [[2026 United States military buildup in the Middle East|Iran]], and Cuba.', 'On 29 January 2026, Executive Order 14380 was signed and entered into force on 30 January', 'authorizing the imposition of additional tariffs on imports into the United States from countries that directly or indirectly supply oil to Cuba.', "On 25 February, the United States emitted a license allowing companies to resell Venezuelan oil to Cuba's private sector.", 'On 16 March, Cuba\'s power grid collapsed leaving the country without power.']
    check_source(background,original['forecast_as_of_utc'])
    outcome,market=exact_manifold(original)
    claims=[
        dict(text='The pinned pre-August-16 overview describes US fuel restrictions on Cuba beginning in January 2026 and resulting fuel shortages and economic disruption. It records a January 29 executive order authorizing additional tariffs on imports from countries supplying oil to Cuba, a February 25 license permitting resale of Venezuelan oil to Cuba’s private sector, and a March 16 power-grid collapse. These describe economic pressure, a limited licensing exception and humanitarian/economic effects before the forecast.',source_ids=[background['source_id']]),
        dict(text='The same historical overview records Trump threatening possible military action against Cuba after the US intervention in Venezuela. A threat, tariff, fuel restriction or power outage does not itself satisfy this military-attack target. The frozen June 18 clarification counts overt US drone/missile strikes, bombing or invasion, while excluding covert sabotage/assassination/kidnapping and proxy support unless overtly under the US banner or leading to open war. The deadline is before the November 3, 2026 midterm elections; no later outcome is inferred from prior threats.',source_ids=[background['source_id']]),
    ]
    return admit(original['event_key'],[background],claims,[outcome],'2026-11-03T00:00:00Z',
        'Exact Manifold ID, full question and entire frozen description including the June 18 clarification match. Overt military attacks are distinguished from economic pressure, threats, covert operations and private/proxy incidents.',
        'The exact binary Manifold contract is explicitly resolved NO with resolution timestamp November 3, 2026 at 10:37:39.034 UTC, after the forecast. This matches the provider label and is a creator/platform settlement, not an exhaustive independent military-incident audit.',
        'Pinned pre-forecast sanctions, fuel exceptions, infrastructure effects and military-threat context provide event-specific background while preserving the exact overt-attack boundary.',
        limits=['Historical crisis/process context, not an exhaustive intelligence or military reporting dossier.', 'Native creator settlement is verified; no independent exhaustive proof of the absence of every qualifying attack is claimed.', 'November 3 UTC start of day is a conservative forecast exclusion bound, not a newly asserted local poll-opening time.', 'Original historical crowd probability and observation date remain unchanged.'],context_level='historical_sanctions_and_military_threat_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':
    verify()
