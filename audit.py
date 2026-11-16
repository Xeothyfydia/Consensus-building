"""Audit saved forecast artifacts without network calls or credentials."""
import json
from pathlib import Path
import re

from pilot import ROOT, MODELS, read, write, valid_probability


def audit(run='runs/pilot-2026-11-16'):
    out = ROOT / run
    questions = read(ROOT / 'data/questions.json')['questions']
    issues = []
    calls = attempts = 0
    costs = []
    for q in questions:
        for index, model in enumerate(MODELS):
            for arm in ('independent', 'consensus_only', 'research_control', 'two_prong'):
                path = out / f"{q['id']}_m{index}_{arm}.json"
                if not path.exists():
                    issues.append({'file': path.name, 'issue': 'missing forecast'})
                    continue
                record = read(path)
                payload = json.loads(record['request']['messages'][1]['content'])
                if arm in ('independent', 'research_control'):
                    forbidden = {'human_report', 'analyst_evidence', 'consensus_informed_forecast'}
                    assert not forbidden.intersection(payload), 'Consensus leaked into control'
                if arm == 'independent':
                    assert 'extra_evidence' not in payload
                if arm == 'research_control':
                    assert 'executed_queries' not in payload['extra_evidence']
                if record.get('status') != 'ok':
                    issues.append({'file': path.name, 'issue': 'failed forecast'})
                    continue
                probability = record['output']['probability']
                assert valid_probability(probability)
                for field in ('evidence_ids', 'limitations'):
                    if not isinstance(record['output'].get(field), list):
                        issues.append({'file': path.name, 'issue': field + ' is not a list'})
                if probability in (0, 1):
                    issues.append({'file': path.name, 'issue': 'exact certainty on unresolved event',
                                   'probability': probability})
    for path in out.glob('*.json'):
        record = read(path)
        if not isinstance(record, dict) or 'request' not in record:
            continue
        calls += 1
        assert record['request']['model'] in MODELS
        assert record['request']['provider']['max_price'] == {'prompt': 0, 'completion': 0}
        for attempt in record['attempts']:
            if 'usage' in attempt:
                attempts += 1
                cost = attempt['usage'].get('cost')
                costs.append(cost)
        if record.get('response_content'):
            try:
                json.loads(record['response_content'].strip().removeprefix('```json').removesuffix('```').strip())
            except ValueError:
                issues.append({'file': path.name, 'issue': 'non-JSON content'})
    # Do not print matched content. Never scan .git object data or credentials.
    for path in ROOT.rglob('*'):
        if not path.is_file() or any(part in ('.git', '__pycache__', '.venv') for part in path.parts):
            continue
        if re.search(rb'sk-or-v1-[a-fA-F0-9]{32,}', path.read_bytes()):
            raise RuntimeError('Credential detected in project artifact; publication blocked')
    assert all(cost == 0 for cost in costs), 'Nonzero or unreported inference cost'
    summary = {'request_records': calls, 'completed_api_responses_including_invalid_outputs': attempts,
               'reported_inference_cost_usd': sum(costs),
               'cost_missing': any(cost is None for cost in costs),
               'forecast_quality_flags': issues,
               'note': 'Cost excludes initial connectivity probes, whose successful responses also reported zero. '
                       'HTTP errors are preserved per request. Quality flags do not alter predictions.'}
    write(out / 'audit.json', summary)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    audit()
