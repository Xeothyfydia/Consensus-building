"""Taiwan invasion target: retain inhabited-island and territorial-control clauses."""
from verify_simple_forecasting_events import BASE,rows
from verify_diverse_elections import historical,exact_native
from curate_simple_event_verification import admit

def verify():
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if 'China invade Taiwan by September' in r['question'])
 a,text=historical('Cross-strait relations','2026-06-21T00:05:23+00:00')
 a['support_quotes']=['the political and economic relations between [[China]] (officially the People\'s Republic of China, or PRC) and [[Taiwan]] (officially the Republic of China, or ROC) across the [[Taiwan Strait]]','the split between the PRC and ROC in 1949','The PRC remains hostile to any formal declaration of independence and maintains its claim over Taiwan']
 claims=[dict(text='The pinned pre-forecast cross-strait overview describes the PRC–ROC relationship across the Taiwan Strait, the 1949 split and the PRC’s continuing claim over Taiwan. This is historical geopolitical context, not a report that a qualifying offensive occurred in the forecast window.',source_ids=[a['source_id']]),dict(text='The contract requires a military offensive intended to establish control over some ROC-administered territory by September 30, 2026 at 11:59 PM Eastern time. It explicitly includes inhabited islands under ROC administration but excludes uninhabited islands. Threats, military exercises or a disruption of shipping are not automatically equivalent to an offensive intended to establish territorial control. Official-confirmation and credible-reporting resolution clauses remain frozen.',source_ids=[a['source_id']])]
 outcome,m=exact_native(original)
 return admit(original['event_key'],[a],claims,[outcome],'2026-10-01T04:00:00Z','The exact native condition, question and full frozen criteria match this September deadline and inhabited-island military-control definition. They are not silently replaced with a mainland-Taiwan-only or blockade-only condition.','The exact native market is closed and UMA-resolved with final No settlement vector, agreeing with the provider label.','Pinned pre-forecast geopolitical context establishes the parties and strait; the supplied contract distinguishes territorial control, relevant islands and deadline.',limits=['Historical geopolitical context rather than a complete contemporaneous military/news dossier.','Native settlement verified, not an independent exhaustive official proof of absence of a qualifying offensive.'],context_level='historical_cross_strait_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':verify()
