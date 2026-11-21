"""Physical diplomatic visit contract, distinct from announcements or overflight."""
from verify_diverse_elections import historical,exact_native
from verify_simple_forecasting_events import BASE,rows
from curate_simple_event_verification import admit

def verify():
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['question']=='Will Putin visit China by May 31?')
 a,text=historical('China–Russia relations',original['forecast_as_of_utc'])
 a['support_quotes']=['Treaty of Good-Neighborliness and Friendly Cooperation','in 2001','The two countries cooperate through multilateral organizations','[[Shanghai Cooperation Organisation]]','[[BRICS]]','state visit]] to [[Moscow]] for the [[2025 Moscow Victory Day Parade|2025 Victory Day Parade]], May 2025']
 claims=[dict(text='The pinned pre-May-10 overview describes China and Russia’s 2001 friendship/cooperation treaty and their cooperation through the Shanghai Cooperation Organisation and BRICS. It also records Xi Jinping’s May 2025 state visit to Moscow. That is historical bilateral-diplomatic context, not a claim that Putin has already entered China during this market’s later window.',source_ids=[a['source_id']]),dict(text='The frozen contract defines a visit as Putin physically entering China’s terrestrial or maritime territory by May 31 at 11:59 PM Eastern time. Overflight of Chinese airspace does not qualify, and a planned itinerary or invitation is not itself physical entry. The historical Xi-to-Moscow visit is not substituted for the opposite-direction Putin-to-China event.',source_ids=[a['source_id']])]
 outcome,m=exact_native(original)
 return admit(original['event_key'],[a],claims,[outcome],'2026-05-20T00:00:00Z','The exact native condition, question and full frozen criteria match Putin physically entering Chinese land or maritime territory by the May deadline, explicitly excluding airspace-only travel.','The exact market is closed and UMA-resolved Yes on May 20, matching the provider label. A prior Xi visit or announcement is not used as outcome proof.','Pinned pre-forecast bilateral institutions and prior leader-level diplomacy establish the setting, while the exact physical-entry criterion remains explicit.',limits=['Historical diplomatic context rather than a verified current travel itinerary or full contemporary news dossier.','Native settlement verified; the May 20 bound is the native closing day, not an independently reconstructed first-entry timestamp.'],context_level='historical_bilateral_diplomatic_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':verify()
