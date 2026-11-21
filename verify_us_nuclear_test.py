"""Historical test context plus exact nuclear-test contract settlement."""
from verify_diverse_elections import historical,exact_native
from verify_simple_forecasting_events import BASE,rows
from curate_simple_event_verification import admit

def verify():
 original=next(r for r in rows(BASE/'event_inputs.jsonl') if 'U.S. test a nuclear weapon' in r['question'])
 a,text=historical('Nuclear weapons testing',original['forecast_as_of_utc'])
 a['support_quotes']=['the United States until 1992','the treaty has not yet entered into force','==Alternatives to full-scale testing==','[[Computer simulation]] is used extensively','Subcritical experiment at the [[Nevada National Security Site]]']
 claims=[dict(text='The pinned pre-forecast testing overview records US underground nuclear testing through 1992 and describes the Comprehensive Nuclear-Test-Ban Treaty as not yet in force. It separately describes alternatives to full-scale testing, including computer simulation and subcritical experimentation. This is historical treaty/testing context, not evidence about an event after the August 2 forecast.',source_ids=[a['source_id']]),dict(text='The frozen contract defines the qualifying event as an intentional non-combat US detonation producing a fission or fusion nuclear chain reaction, regardless of yield. It excludes accidents, dirty bombs and third-party actions, and permits credible attribution of an unclaimed US test. A missile launch, simulation, or an experiment’s name alone does not establish that definition. The exact wording is retained rather than replaced by a looser headline interpretation.',source_ids=[a['source_id']])]
 outcome,m=exact_native(original)
 return admit(original['event_key'],[a],claims,[outcome],'2026-10-01T04:00:00Z','The exact native condition, question and full frozen definition match the September 30 Eastern-time nuclear-test target, retaining yield, attribution and exclusion clauses.','The exact native market is closed and UMA-resolved No, agreeing with the provider label. No label is inferred from the mere existence of stockpile-stewardship work.','Pinned historical testing/treaty context establishes the baseline and distinct technical categories; full event criteria are preserved.',limits=['Historical policy/technical context, not a complete 2026 test-intelligence dossier.','Native settlement verified; no independent exhaustive monitoring audit or expanded interpretation of laboratory fusion experiments is claimed.'],context_level='historical_nuclear_testing_and_treaty_context',label_evidence_kind='native_platform_settlement')

if __name__=='__main__':verify()
