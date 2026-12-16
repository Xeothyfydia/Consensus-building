from pathlib import Path
from datetime import datetime as dt,timedelta
import json
urls={'ca0': 'https://www.ppic.org/publication/ppic-statewide-survey-californians-and-their-government-may-2026/', 'ca4': 'https://www.ppic.org/publication/ppic-statewide-survey-californians-and-their-government-september-2026/', 'ca0p': 'https://www.ppic.org/pdf/ppic-statewide-survey-californians-and-their-government-may-2026.pdf', 'ca4p': 'https://www.ppic.org/pdf/ppic-statewide-survey-californians-and-their-government-september-2026.pdf', 'fr172': 'https://tolunacorporate.com/wp-content/uploads/2026/09/Rapport-Toluna-Barometre-Presidentielle-2027-Vague-4-M6-RTL-Aout-2026.pdf', 'fr170': 'https://tolunacorporate.com/wp-content/uploads/2026/09/Rapport-Toluna-Barometre-Presidentielle-2027-Vague-5-M6-RTL-14-septembre-2026.pdf', 'bgjul': 'https://epicenter.bg/article/-quot-Global-Metriks-quot--Iliyana-Yotova-tragva-kato-favorit-za-vota--izbiratelite-na-PB-ya-podkrepyat/427544/11/0', 'bgsep': 'https://btvnovinite.bg/bulgaria/parvo-prouchvane-na-market-links-kakvi-sa-naglasite-predi-prezidentskite-izbori.html', 'rs74': 'https://www.blic.rs/vesti/politika/rejtinzi-stranaka-prema-agenciji-faktor-plus-sns-na-45-odsto/xhhzp00', 'rs72': 'https://www.blic.rs/vesti/politika/najnovije-istrazivanje-javnog-mnjenja-evo-koliko-imaju-vucic-i-sns-koliko-studenti/hf1b1nz', 'za503': 'https://www.thecommonsense.co.za/Politics/anc-support-collapses-johannesburg', 'za499': 'https://www.ipsos.com/en-za/key-metros-remain-battlegrounds-ahead-november-local-government-elections', 'za499p': 'https://www.ipsos.com/sites/default/files/ct/news/documents/2026-09/Key%20metros%20remain%20battlegrounds%20ahead%20of%20the%20November%20Local%20Government%20Elections_Ipsos_Press%20Release_4%20September%202026-Charts.pdf'}
inv=list(map(json.loads,open('../inventory.jsonl')))
facts=[]
def add(prefix,source,period,series,val,proof):
 event,={r['event_key'] for r in inv if r['event_key'].startswith(prefix)}
 pub=dt.fromisoformat(period+'T12:00:00+00:00')+timedelta(days=1)
 assert any(pub<dt.fromisoformat(r['crowd_observed_at_utc']) and pub+timedelta(days=1)<=dt.fromisoformat(r['as_of_utc']) for r in inv if r['event_key']==event)
 facts.append(dict(event_key=event,series=series,value=val,unit='%',period=period,published_by=pub.isoformat(),url=urls[source],proof=proof))
ca='PPIC California likely voters, yes on proposed one-time billionaire tax'
add('kalshi:KXCAWEALTHTAX','ca0p','2026-05-28',ca,54,'PPIC May survey, Q28, likely voters, proposed measure, 54% yes. Fieldwork May 14–18. UTC publication date from datePublished at '+urls['ca0'])
add('kalshi:KXCAWEALTHTAX','ca4p','2026-09-16',ca,52,'PPIC September survey, Q27, likely voters, Proposition 40, 52% yes. Fieldwork September 4–10. UTC publication date from datePublished at '+urls['ca4'])
fr='Toluna national presidential first-round intention for Glucksmann with Attal, Philippe and Le Pen'
add('kalshi:KXFRPSNOM','fr172','2026-09-01',fr,10,'M6/RTL Toluna wave 4, August, first scenario current column, 10%. PDF Last-Modified September 1 at 09:37 GMT. General election scenario, distinct from primary support.')
add('kalshi:KXFRPSNOM','fr170','2026-09-14',fr,9,'M6/RTL Toluna wave 5 dated September 14, first scenario, 9%. General election scenario, distinct from primary support.')
rs='Faktor Plus, Serbian parliamentary voting intention for SNS'
add('polymarket:0xf47e8','rs74','2025-08-02',rs,45.1,'Blic August 2 reports 45.1% for Srpska napredna stranka. Older baseline of party strength only.')
add('polymarket:0xf47e8','rs72','2026-04-30',rs,46.4,'Blic April 30 reports 46.4% for SNS with Vučić. Parliamentary party support only.')
add('kalshi:KXBULGARIA','bgjul','2026-07-28','Global Metrics, would definitely vote for Yotova',30,'Epicenter.bg July 28, question on personal support, 30% definite and 20.2% leaning. The separate 39.7% figure refers to a party-backed candidate.')
add('kalshi:KXBULGARIA','bgsep','2026-09-30','Market Links, Yotova–Valchev presidential ticket support',41.4,'bTV September 30 reports 41.4% for this ticket. Market Links surveyed 1,006 adults September 26–29.')
za='Johannesburg municipal voting intention for Mashaba’s ActionSA, mixed polling methods'
add('kalshi:KXJOHANNESBURG','za503','2026-08-05',za,10,'The Common Sense August 5, SRF July 8–31, Johannesburg sample 504, 10% support for ActionSA among likely voters.')
add('kalshi:KXJOHANNESBURG','za499p','2026-09-04',za,14,'Ipsos registered voters, metro chart, ACTIONSA row and Johannesburg column, 14%. June–July interviews overlap earlier release. Different sample and turnout basis. September 4 release at '+urls['za499'])
Path('facts.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in facts))
