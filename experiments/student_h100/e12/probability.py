"""Probability-only student matched to E19B's original full-precision control."""
import json
import os
from pathlib import Path
import shutil
import sys
from types import SimpleNamespace

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'e19b'))
import run as paired
from run import build, exact, fingerprint, sha, train, v

ROOT = v.ROOT/'e12-2b-v1'
CONTROL = paired.ROOT/'control'
LINE = ('RATIONALE: <at most 80 words: the specific facts that matter, whether the crowd '
        'already reflects them, and the size and direction of any adjustment>\n')


def shorten(messages):
    system, user = messages
    text = user['content']
    assert text.count(LINE) == 1 and text.endswith(LINE +
        'PROBABILITY: <your probability that the question resolves Yes, a decimal between 0 and 1>')
    return [system, dict(user, content=text.replace(LINE, ''))]


def inputs():
    control, _, report = build()
    assert report == json.loads((paired.HERE/'verified.json').read_text())
    examples = []
    for msgs, answer in control:
        why, target = answer.split('\n')
        assert why.startswith('RATIONALE: ') and target.startswith('PROBABILITY: ')
        assert v.parse(target, True) is not None and v.parse(target, True) == v.parse(answer, True)
        examples.append((shorten(msgs), target))
    original = [exact(r) for r in v.load_rows(v.DATA/'inputs.jsonl.gz','validation')]
    assert fingerprint(original) == report['validation_sha256']
    rows = [dict(r, messages=shorten(r['messages'])) for r in original]
    assert len(rows)==499 and len(examples)==2061
    return examples, rows, report


def baseline(rows, report):
    assert json.loads((CONTROL/'dataset.json').read_text()) == report
    manifest = json.loads((CONTROL/'validation/manifest.json').read_text())
    assert manifest['validation']==report['validation_sha256'] and manifest['revision']==v.REV
    old = json.loads((CONTROL/'predictions.json').read_text())
    assert len(old)==499 and all(type(p) in (int,float) and 0<=p<=1 for p in old.values())
    frozen = json.loads((v.HERE/'validation_dec15/E19B.json').read_text())
    for group, result in paired.score(rows,old,old).items():
        for mode in ['checkpoint','family']:
            b = result['complete_only'][mode]['brier']
            ref = frozen[group]['complete_only'][mode]['brier']
            for key in ['precision_control','crowd']:
                assert abs(b[key]-ref[key]) < 1e-12, (group,mode,key)
    return old


def score(rows, old, new):
    # Reuse the original estimand and resampling. Rename the treatment only.
    report = paired.score(rows,old,new)
    for group in report.values():
        group['probability_only_parsed'] = group.pop('e19b_parsed')
        for policy in ['crowd_fallback','complete_only']:
            if policy in group:
                for mode in ['checkpoint','family']:
                    b = group[policy][mode]['brier']
                    b['probability_only'] = b.pop('e19b')
    return report


def lock(path, obj):
    if path.exists():
        assert json.loads(path.read_text())==obj, f'Incompatible run: {path}'
    else:
        v.save(path,obj)


def main(mode):
    if not __debug__:
        raise RuntimeError('Do not disable assertions')
    examples, rows, report = inputs()
    old = baseline(rows,report)
    scratch = Path(os.environ['FORECAST_SCRATCH'])/'students-e12-v1'
    out = scratch/'probability_only'
    ROOT.mkdir(parents=True,exist_ok=True)
    manifest = dict(training=fingerprint(examples),validation=fingerprint(rows),
                    control=fingerprint(old),revision=v.REV,examples=len(examples),
                    code=[sha(Path(p).read_bytes()) for p in
                          (__file__,train.__file__,v.__file__,paired.__file__)])
    lock(ROOT/'manifest.json',manifest)
    if mode=='preflight':
        from huggingface_hub import snapshot_download
        snap = Path(snapshot_download(v.MODEL,revision=v.REV,local_files_only=True))
        assert (snap/'config.json').is_file() and any(snap.glob('*.safetensors'))
        for f in snap.glob('*.safetensors.index.json'):
            assert all((snap/x).is_file() for x in set(json.loads(f.read_text())['weight_map'].values()))
        print('E12 verified 2061 probability targets, 499 validation inputs and saved E19B control.')
    elif mode=='train':
        train.prepare = lambda teacher,directory: examples
        train.run(SimpleNamespace(teacher='probability_only',forecasts=None,output=scratch))
        assert (out/'dataset.sha256').read_text().strip()==manifest['training']
        assert (out/'complete').read_text().strip()=='387 steps'
        folder = ROOT/'adapter'
        folder.mkdir(exist_ok=True)
        for src in (out/'adapter').iterdir():
            if not src.is_file():
                continue
            dst = folder/src.name
            if not dst.exists():
                tmp = dst.with_suffix(dst.suffix+'.tmp')
                shutil.copy2(src,tmp)
                tmp.replace(dst)
            assert sha(dst.read_bytes())==sha(src.read_bytes())
        lock(ROOT/'trained.json',dict(steps=387,adapter=sha((folder/'adapter_model.safetensors').read_bytes())))
    elif mode=='evaluate':
        v.ADAPTER = ROOT/'adapter'
        v.OUT = ROOT/'validation'
        v.OUT.mkdir(exist_ok=True)
        digest = sha((v.ADAPTER/'adapter_model.safetensors').read_bytes())
        assert json.loads((ROOT/'trained.json').read_text())==dict(steps=387,adapter=digest)
        lock(v.OUT/'manifest.json',dict(adapter=digest,**manifest))
        records = [r for arm,r in v.generate(rows) if arm=='student']
        assert len(records)==499
        new = {r['id']:r['probability'] for r in records}
        result = score(rows,old,new)
        result['output_checks'] = dict(cutoffs=sum(r['cutoff'] for r in records),
            probability_line_only=sum(r['probability'] is not None and
                r['answer'].strip().startswith('PROBABILITY:') and
                len(r['answer'].strip().splitlines())==1 for r in records))
        v.save(ROOT/'predictions.json',new)
        v.save(ROOT/'scores.json',result)
        print(json.dumps(result['all'],indent=2),result['output_checks'])
    else:
        raise ValueError(mode)


if __name__=='__main__':
    main(sys.argv[1])
