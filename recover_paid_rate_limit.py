"""One explicit post-run recovery for transient HTTP 429; preserve failed records."""
import json
import paid_checkpoint_test as run
import pilot
from three_model_flat_test import validate_flat


def main():
    rows=pilot.read(run.OUT/'forecast_results.json')
    packets={p['snapshot_id']:p for p in pilot.read(run.OUT/'packets.json')}
    configs={c['id']:c for c in run.MODELS}
    for row in rows:
        if row['status']!='blocked':continue
        folder=run.OUT/row['model_slug']/row['snapshot_id'];failed=folder/'after_consensus.json'
        if not failed.exists():continue
        record=pilot.read(failed)
        if not record['attempts'] or not all(a.get('http_status')==429 for a in record['attempts']):continue
        payload=json.loads(record['request']['messages'][1]['content']);p=packets[row['snapshot_id']]
        try:
            output=run.call(folder,'after_consensus_recovery',configs[row['model_id']],payload,max_attempts=1)
            if pilot.read(folder/'after_consensus_recovery.json')['request_sha256']!=record['request_sha256']:raise RuntimeError('Recovery request drift')
            errors=[]
            try:validate_flat(output,{s['source_id'] for s in p['human_registry']+p['context_sources']}|{'C1'},row['crowd_probability'],row['initial_output']['probability'])
            except ValueError as exc:errors.append(str(exc))
            row.update(status='completed_pending_review',proposed_output=output,validation_errors=errors,recovery_record='after_consensus_recovery.json',original_failed_record='after_consensus.json')
        except RuntimeError as exc:row['recovery_error']=str(exc)
        pilot.write(run.OUT/'forecast_results.json',rows)

if __name__=='__main__':main()
