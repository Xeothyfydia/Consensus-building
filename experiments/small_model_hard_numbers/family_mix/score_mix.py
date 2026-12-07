"""Score the frozen family sample only after all predictions exist. Labels are kept outside inference."""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path
import numpy as np

from build_packets import HERE, read
sys.path.insert(0,str(HERE.parent))
from score import aggregate

def checkpoint_mix(manifest, losses, population):
    """Use family checkpoint volume within domain, then restore full domain shares."""
    volumes = Counter((r["domain"], r["family"]) for r in population)
    totals = Counter(r["domain"] for r in population)
    point = np.zeros(3)
    simulations = np.zeros((4000, 3))
    rng = np.random.default_rng(0)
    for domain, total in sorted(totals.items()):
        ids = [i for i, row in enumerate(manifest) if row["domain"] == domain]
        mass = np.array([volumes[domain, manifest[i]["family"]] for i in ids])
        if not len(ids) or np.any(mass == 0):
            raise ValueError(f"Missing checkpoint coverage for {domain}")
        values = losses[ids] * mass[:, None]
        share = total / len(population)
        point += share * values.sum(axis=0) / mass.sum()
        # One manifest row per family. Keep paired losses together in each draw.
        draw = rng.integers(len(ids), size=(len(simulations), len(ids)))
        simulations += share * values[draw].sum(axis=1) / mass[draw].sum(axis=1)[:, None]
    names = ["crowd", "with_hn", "no_hn"]
    result = {"target_checkpoints": dict(totals), "brier": dict(zip(names, point))}
    for i, j in ((1, 0), (2, 0), (1, 2)):
        result[f"{names[i]}_minus_{names[j]}"] = {
            "diff": point[i] - point[j],
            "ci95": np.percentile(simulations[:, i] - simulations[:, j], [2.5, 97.5]).tolist()
        }
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("dataset", type=Path, help="Directory containing the pinned training_data")
    parser.add_argument("outputs", type=Path)
    args=parser.parse_args()
    manifest=read(HERE/"manifest.jsonl")
    counts=json.loads((HERE/"population.json").read_text())["full_family_counts"]
    n=Counter(r["category"] for r in manifest)
    assert len({r['family'] for r in manifest})==len(manifest)
    labels={r['event_key']:r['label'] for r in json.loads((args.dataset/"simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json").read_text())}
    for name in ["expansion","validation_extension"]:
        for k,v in json.loads((args.dataset/"multi_checkpoint_v1"/(name+"_labels_DO_NOT_PROMPT.json")).read_text()).items():
            labels[k]=float(v["outcome_prices"][v["outcomes"].index("Yes")])
    report={}
    for d in sorted(args.outputs.glob('Qwen3.5-9B__*')):
        recs=read(d/'forecasts.jsonl')
        by_key={(r['id'],r['arm']):r for r in recs}
        expected={(m['checkpoint_id'],a) for m in manifest for a in ('with_hn','no_hn')}
        if set(by_key)!=expected or len(recs)!=len(expected):
            raise ValueError(f'Incomplete or duplicated forecast file: {d}')
        rows=[]; errors=Counter()
        for m in manifest:
            c=m['crowd_probability']; y=labels[m['event_key']]
            assert y in (0,1)
            probs=[c]
            for a in ('with_hn','no_hn'):
                r=by_key[m['checkpoint_id'],a]; assert r['crowd']==c and len(r['samples'])==2
                probs.append(aggregate(r['samples'],c)[0])
                errors.update(s['error'] or 'parsed' for s in r['samples'])
            rows.append((np.array(probs)-y)**2)
        losses=np.array(rows); dres={'answers':dict(errors)}
        for domain in ('overall','political','nonpolitical'):
            ids=[j for j,m in enumerate(manifest) if domain=='overall' or domain==m['domain']]
            strata={}
            for j in ids: strata.setdefault(manifest[j]['category'],[]).append(j)
            rng=np.random.default_rng(0)
            weights=np.array([counts[g]/n[g]*len(ii) for g,ii in strata.items()])
            means=[]; boot=[]
            for ii in strata.values():
                means.append(losses[ii].mean(axis=0));boot.append(losses[rng.choice(ii,(4000,len(ii)))].mean(axis=1))
            point=np.average(means,axis=0,weights=weights)
            sims=np.average(boot,axis=0,weights=weights)
            names=['crowd','with_hn','no_hn']
            result={'families':len(ids),'brier':dict(zip(names,point))}
            for i,j in ((1,0),(2,0),(1,2)):
                result[f'{names[i]}_minus_{names[j]}']={'diff':point[i]-point[j],'ci95':np.percentile(sims[:,i]-sims[:,j],[2.5,97.5]).tolist()}
            dres[domain]=result
        population = read(args.dataset / "multi_checkpoint_v1/full/checkpoints.jsonl")
        dres["checkpoint_weighted_overall"] = checkpoint_mix(manifest, losses, population)
        report[d.name]=dres
    if not report: raise SystemExit('No completed 9B run to score')
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
