"""One-event exploratory diagnostic, isolated from outcome data until scoring."""
import json
from pathlib import Path
import pilot

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'runs/nrsc-nemotron-diagnostic-2026-11-17'
MODEL='nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free'

def packet():
    versions=pilot.read(ROOT/'data/acquisition/original_question_versions.json')[0]
    q=next(q for q in versions['selected_question_versions'] if q['id']=='42088')
    reviewed=[r for r in pilot.read(ROOT/'data/acquisition/targeted_reviews.json') if r['event_id']=='42088']
    def brief(r):
        fields=['author','publication_date','role','prediction','probability','published_reasoning','explicit_assumptions','counterarguments','revision_triggers','dependency','archive_url','capture_timestamp','payload_sha256','locator']
        return {k:r[k] for k in fields}
    analysts=[brief(r) for r in reviewed if r['role'] in ('qualitative_analyst_forecast','quantified_analyst_forecast')]
    followup=[brief(r) for r in reviewed if r['role']=='primary_legal_context_not_directional_forecast']
    context={'as_of':'2026-05-10T00:15:00+00:00','evidence_cutoff':'2026-05-10T00:00:00+00:00','question':q['question'],'resolution_criteria':q['market_info_resolution_criteria'],
      'common_factual_context':['The Supreme Court heard argument in NRSC v. FEC on December 9, 2025. The case challenges limits on coordinated spending between parties and their candidates.','The Supreme Court upheld the constitutionality of coordinated party expenditure limits in Colorado II in 2001.'],
      'common_context_provenance':['https://web.archive.org/web/20260417100614/https://www.everycrsreport.com/reports/LSB11419.html'],
      'simulation_limitations':'Use only provided historical facts. No tools or internet available. Do not use later events remembered from training. This instruction cannot guarantee absence of contamination.'}
    return {'context':context,'analysts':analysts,'followup':followup,'baseline':{'probability':float(q['freeze_datetime_value']),'timestamp':q['freeze_datetime'],'provenance':versions['source_url']}}

def run():
    OUT.mkdir(parents=True,exist_ok=True)
    catalog=pilot.get('https://openrouter.ai/api/v1/models')['data']
    selected=[m for m in catalog if m['id']==MODEL]
    if len(selected)!=1 or any(float(selected[0]['pricing'][k])!=0 for k in ('prompt','completion')):
        raise RuntimeError('Required free model unavailable')
    pilot.write(OUT/'model_metadata.json',{'checked_at':pilot.now(),'model':selected[0],'historical_weights_attested':False})
    p=packet();pilot.write(OUT/'evidence_packet.json',p)
    ctx=p['context']
    def forecast(name,extra):
        return pilot.call(OUT,name,MODEL,{'task':'Forecast the exact YES event. Return probability and a brief evidence-based explanation, sources used, and uncertainties.',**ctx,**extra},'forecast')
    consensus=pilot.call(OUT,'analyst_report',MODEL,{'task':'Summarize analyst views and their published reasons. Return probability (null if no defensible combined estimate), source_probabilities, agreement, disagreements, missing_evidence and dependence. Do not invent numeric probabilities for qualitative views. Keep the reported 60% chance of prevailing distinct from the exact YES criterion.',**ctx,'analyst_sources':p['analysts']},'consensus')
    independent=forecast('independent',{})
    consensus_only=forecast('consensus_only',{'initial_forecast':independent,'analyst_report':consensus})
    plan=pilot.call(OUT,'missing_evidence_plan',MODEL,{'task':'Identify up to two missing historical facts or opposing arguments worth checking. Return queries (one or two strings), needs, and why. Do not assert that anything is missing from all human analysis based on two sources.',**ctx,'initial_forecast':independent,'analyst_report':consensus},'plan')
    pilot.write(OUT/'followup_selection.json',{'selection_policy':'Fixed precollected, independently archived CRS overview; human review of model needs is pending. No live search snippets enter model prompts.','model_plan':plan,'evidence':p['followup'],'claim_of_autonomous_targeted_retrieval':False})
    control=forecast('extra_evidence_control',{'initial_forecast':independent,'followup_evidence':p['followup']})
    two=forecast('two_prong',{'initial_forecast':independent,'consensus_only_forecast':consensus_only,'analyst_report':consensus,'followup_evidence':p['followup']})
    pilot.write(OUT/'forecasts.json',{'event_id':'42088','status':'completed_unscored','actual_run_date':pilot.now(),'simulated_forecast_at':ctx['as_of'],'contamination_free_certified':False,'independent':independent['probability'],'consensus_only':consensus_only['probability'],'extra_evidence_control':control['probability'],'two_prong':two['probability'],'archived_crowd':p['baseline']['probability'],'simple_average':(independent['probability']+p['baseline']['probability'])/2})

if __name__=='__main__':run()
