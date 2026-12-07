"""Builds the input set for the small-model hard-number test (Dec 3 2026).

All 550 numeric checkpoint rows that have audited hard numbers: round 1 (84 k-rows, crowd-mistakes thread),
round 2 (310 n-rows) and round 3 (136 c-rows + 20 w-rows). Each row is exactly what the blinded Claude
forecasters saw (same input text, same audited hard numbers), taken from their batch files.

Writes (no outcomes in either file):
  inputs.jsonl  id, round, forecast_as_of_utc, crowd_probability_yes, crowd_observed_at_utc, input, hard_numbers
  meta.jsonl    id, round, checkpoint_id, event_key, family, domain, split, position, of, group (for scoring only)

Run from the repository root:  python -X utf8 experiments/small_model_hard_numbers/build_inputs.py
Round 1 batches are read from branch claude/project-thread-ai1ufp (git show), so fetch it first.
"""
import glob
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
STEP2 = os.path.join(HERE, '..', 'multi_checkpoint_step2')
sys.path.insert(0, os.path.join(HERE, '..', 'multi_checkpoint_step1'))
import run_step1 as s1  # noqa: E402

R1_BRANCH = 'origin/claude/project-thread-ai1ufp'
R1_DIR = 'experiments/crowd_mistakes/checkpoints/inputs/hard_numbers'


def git(*args):
    return subprocess.run(['git', *args], cwd=os.path.join(HERE, '..', '..'), capture_output=True, text=True, check=True,
                          encoding='utf-8').stdout


def jsonl(text):
    return [json.loads(l) for l in text.splitlines() if l.strip()]


def main():
    batches = {1: [], 2: [], 3: []}
    for path in git('ls-tree', '-r', '--name-only', R1_BRANCH, R1_DIR).split():
        batches[1] += jsonl(git('show', f'{R1_BRANCH}:{path}'))
    for rnd, sub in ((2, 'hard_numbers_round2'), (3, 'hard_numbers_round3')):
        for path in sorted(glob.glob(os.path.join(STEP2, sub, 'batches', 'batch_*.jsonl'))):
            batches[rnd] += jsonl(open(path, encoding='utf-8').read())

    by_cp = {r['checkpoint_id']: r for r in s1.load_rows()}
    key1 = json.load(open(os.path.join(STEP2, 'hard_numbers_inputs', 'checkpoint_key.json'), encoding='utf-8'))
    rows2 = {r['id']: r for r in jsonl(open(os.path.join(STEP2, 'hard_numbers_round2', 'rows.jsonl'), encoding='utf-8').read())}
    rows3 = {}
    for name in ('rows.jsonl', 'rows_wiki.jsonl'):
        rows3.update({r['id']: r for r in jsonl(open(os.path.join(STEP2, 'hard_numbers_round3', name), encoding='utf-8').read())})

    inputs, meta = [], []
    for rnd in (1, 2, 3):
        for b in sorted(batches[rnd], key=lambda r: r['id']):
            assert b['hard_numbers'] is not None, b['id']
            inputs.append({'id': b['id'], 'round': rnd, **{k: b[k] for k in (
                'forecast_as_of_utc', 'crowd_probability_yes', 'crowd_observed_at_utc', 'input', 'hard_numbers')}})
            if rnd == 1:
                cp = key1[b['id']]['checkpoint_id']
                src, group = by_cp[cp], 'round1'
                m = dict(checkpoint_id=cp, event_key=src['event'], family=src['family'], domain=src['domain'],
                         split=src['split'], position=src['position'], of=src['of'])
            elif rnd == 2:
                src = rows2[b['id']]
                group = src['group']
                m = dict(checkpoint_id=src['checkpoint_id'], event_key=src['event_key'], family=src['family'],
                         domain=by_cp[src['checkpoint_id']]['domain'], split=src['split'],
                         position=src['position'], of=src['of'])
            else:
                src = rows3[b['id']]
                group = 'central_bank' if b['id'].startswith('c') else 'wiki_numeric'
                m = {k: src[k] for k in ('checkpoint_id', 'event_key', 'family', 'domain', 'split', 'position', 'of')}
            assert abs(src.get('crowd_probability', src.get('p', b['crowd_probability_yes'])) - b['crowd_probability_yes']) < 1e-9, b['id']
            meta.append({'id': b['id'], 'round': rnd, 'group': group, **m})

    assert len(inputs) == 550 and len({r['id'] for r in inputs}) == 550, len(inputs)
    with open(os.path.join(HERE, 'inputs.jsonl'), 'w', encoding='utf-8') as f:
        for r in inputs:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    with open(os.path.join(HERE, 'meta.jsonl'), 'w', encoding='utf-8') as f:
        for r in meta:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    import collections
    print(len(inputs), 'rows;', dict(collections.Counter(r['round'] for r in inputs)),
          dict(collections.Counter(m['split'] for m in meta)), len({m['event_key'] for m in meta}), 'events',
          len({m['family'] for m in meta}), 'families')


if __name__ == '__main__':
    main()
