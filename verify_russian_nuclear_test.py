"""Nuclear-test definition and dated historical context, with native settlement."""
from verify_diverse_elections import historical,exact_native
from verify_simple_forecasting_events import BASE,rows
from curate_simple_event_verification import admit

def verify():
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if 'Russia test a nuclear weapon' in r['question'])
 a,text=historical('Nuclear weapons testing','2026-08-02T00:06:26+00:00')
 a['support_quotes']=['Underground tests conducted by the Soviet Union continued until 1990','the treaty has not yet entered into force','==Alternatives to full-scale testing==','[[Computer simulation]] is used extensively']
 claims=[dict(text='The pinned pre-forecast testing overview records Soviet underground nuclear tests continuing until 1990 and describes the Comprehensive Nuclear-Test-Ban Treaty as not yet in force. It separately discusses alternatives to full-scale testing, including simulation. Soviet historical tests are not presented as Russian tests within this contract’s 2026 window.',source_ids=[a['source_id']]),dict(text='The frozen contract requires an intentional non-combat Russian detonation producing a nuclear chain reaction through fission or fusion, regardless of yield, by September 30 at 11:59 PM Eastern time. Accidents, dirty bombs and third-party tests do not count. An unclaimed event can qualify with credible attribution to Russia. A threat, policy announcement, missile launch or simulation is not automatically such a detonation.',source_ids=[a['source_id']])]
 outcome,m=exact_native(original)
 return admit(original['event_key'],[a],claims,[outcome],'2026-10-01T04:00:00Z','The exact condition, title and full frozen native nuclear-test criteria match Russia, the September deadline, attribution rules and exclusions.','The exact native market is closed and UMA-resolved No, agreeing with the provider label. No result is inferred solely from historical testing behavior.','Pinned historical treaty/testing context supplies a baseline while the exact physical-event and attribution criteria remain explicit.',limits=['Historical policy/technical context, not a complete 2026 monitoring or policy-news dossier.','Outdated ratification counts and the source’s old as-of-most-recent-test wording are not used.','Native settlement verified, not an independent exhaustive monitoring audit.'],context_level='historical_nuclear_testing_and_treaty_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':verify()
