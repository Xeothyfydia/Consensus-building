"""Named de-facto leadership target, distinct from a previous succession."""
from verify_diverse_elections import historical,exact_native
from verify_simple_forecasting_events import BASE,rows
from curate_simple_event_verification import admit

def verify():
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if r['question']=='Iran leadership change by July 31?')
 a,text=historical('Mojtaba Khamenei',original['forecast_as_of_utc'])
 a['support_quotes']=['| name               = Mojtaba Khamenei','| office             = Supreme Leader of Iran','| term_start         = 8 March 2026','| president          = [[Masoud Pezeshkian]]',"Ali Khamenei's death]] on 28 February",'[[Interim Leadership Council]]']
 claims=[dict(text='The pinned pre-forecast biography records Mojtaba Khamenei becoming Supreme Leader on March 8, 2026, following Ali Khamenei’s February 28 death and an interim leadership council. It separately identifies Masoud Pezeshkian as president. This establishes the named officeholder and prior succession; the father’s death is not a new departure by Mojtaba or a presidential leadership change.',source_ids=[a['source_id']]),dict(text='The frozen target is Mojtaba ceasing to be Iran’s de facto leader during the specified window ending July 31. Removal, detention, loss of position or prevention from exercising de facto leadership can qualify; an official resignation/removal announcement can count before its effective date. A formal title alone does not prove actual exercise of power, while rumors or the prior Ali-to-Mojtaba succession must not be substituted for the named target.',source_ids=[a['source_id']])]
 outcome,m=exact_native(original)
 return admit(original['event_key'],[a],claims,[outcome],'2026-08-01T04:00:00Z','The exact native condition, title and full frozen criteria match Mojtaba Khamenei ceasing de facto leadership by the July deadline, rather than Ali Khamenei’s earlier death or a change in the presidency.','The exact native market is closed and UMA-resolved No, agreeing with the provider label. A historical appointment or blank term-end field is not used as proof of continued de facto rule at the deadline.','Pinned pre-forecast named-person, office and succession context distinguishes prior events, formal office and the actual de-facto-leadership target.',limits=['Historical office/succession context rather than a full contemporaneous intelligence or medical-status dossier.','Native settlement verified, not an independent exhaustive assessment of de facto command or every removal rumor.'],context_level='historical_named_leadership_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':verify()
