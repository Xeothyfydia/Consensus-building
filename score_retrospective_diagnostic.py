"""Score completed forecasts separately, loading labels only after completion."""
import argparse
import hashlib
import json
from pathlib import Path
import pilot

def score(run):
    forecast_file=run/'forecasts.json'
    forecasts=pilot.read(forecast_file)
    if forecasts.get('status')!='completed_unscored':
        raise ValueError('Forecasts must complete before labels are read')
    label_file=pilot.ROOT/'data/retrospective-candidates/current_events_shortlist.json'
    candidates=pilot.read(label_file)['questions']
    matches=[row for row in candidates if str(row['question']['id'])==forecasts['event_id']]
    if len(matches)!=1:raise ValueError('Resolution match is not unique')
    row=matches[0]
    # Provider dataset records, independently retained from model inputs.
    resolution=row['resolution']
    if resolution.get('resolved') is not True or type(resolution.get('resolved_to')) not in (int,float) or resolution['resolved_to'] not in (0,1):
        raise ValueError('Requires a resolved binary outcome')
    outcome=resolution['resolved_to']
    arms=['independent','consensus_only','extra_evidence_control','two_prong','archived_crowd','simple_average']
    if not all(pilot.valid_probability(forecasts.get(arm)) for arm in arms):
        raise ValueError('Invalid or missing forecast')
    scores={arm:(forecasts[arm]-outcome)**2 for arm in arms}
    records=[]
    for f in run.glob('*.json'):
        obj=pilot.read(f)
        if isinstance(obj,dict) and 'attempts' in obj:records.extend(obj['attempts'])
    result={'scored_at':pilot.now(),'event_id':forecasts['event_id'],'event_count':1,'outcome':outcome,
      'resolution_record':resolution,'resolution_source_file':str(label_file.relative_to(pilot.ROOT)),
      'resolution_source_file_sha256':hashlib.sha256(label_file.read_bytes()).hexdigest(),
      'forecast_file_sha256':hashlib.sha256(forecast_file.read_bytes()).hexdigest(),
      'brier_scores':scores,'differences':{'two_prong_minus_consensus_only':scores['two_prong']-scores['consensus_only'],'two_prong_minus_extra_evidence_control':scores['two_prong']-scores['extra_evidence_control'],'two_prong_minus_independent':scores['two_prong']-scores['independent']},
      'successful_api_responses':sum('response_id' in a for a in records),'recorded_attempt_entries':len(records),
      'reported_inference_cost':sum(float(a.get('usage',{}).get('cost') or 0) for a in records),
      'limitations':['One coverage-selected event; descriptive scores only.','Model serving checkpoint not attested; no certified contamination-free claim.','Fixed precollected follow-up, not autonomous search or an independent equal-budget search arm.']}
    pilot.write(run/'scores.json',result)
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('run',type=Path);args=parser.parse_args();score(args.run)
