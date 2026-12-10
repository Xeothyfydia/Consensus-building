"""Score frozen arms; argument: expanded training_data directory."""
import json, sys
from pathlib import Path
import numpy as np

here=Path(__file__).resolve().parent
data=Path(sys.argv[1])
records=list(map(json.loads,(here/"predictions.jsonl").read_text().splitlines()))
events={r["event"] for r in records}
labels={r["event_key"]:r["label"] for r in json.loads((data/"simple_forecasting_v1/verification/event_reviews_DO_NOT_PROMPT.json").read_text()) if r["event_key"] in events}
for name in ("expansion","validation_extension"):
    for k,v in json.loads((data/f"multi_checkpoint_v1/{name}_labels_DO_NOT_PROMPT.json").read_text()).items():
        if k in events:
            labels[k]=float(v["outcome_prices"][v["outcomes"].index("Yes")])
arms=["crowd","teacher","momentum","capped","combined"]
report={}
for domain in ["overall","political","nonpolitical"]:
    subset=[r for r in records if domain=="overall" or r["domain"]==domain]
    groups={}
    for r in subset:
        assert all(0<=r[a]<=1 for a in arms)
        groups.setdefault(r["family"],[]).append([(r[a]-labels[r["event"]])**2 for a in arms])
    sums=np.array([np.sum(v,axis=0) for v in groups.values()])
    sizes=np.array([len(v) for v in groups.values()])
    draws=np.random.default_rng(42).integers(len(groups),size=(10000,len(groups)))
    for mode in ["checkpoint","family"]:
        x,w=(sums,sizes) if mode=="checkpoint" else (sums/sizes[:,None],np.ones_like(sizes))
        b=x.sum(axis=0)/w.sum()
        boot=x[draws].sum(axis=1)/w[draws].sum(axis=1)[:,None]
        report[domain+"/"+mode]=dict(n=len(subset),families=len(groups),brier=dict(zip(arms,b)),
            gain_vs_teacher={a:[b[1]-b[i],*np.quantile(boot[:,1]-boot[:,i],[.025,.975])] for i,a in enumerate(arms)})
assert abs(report["overall/checkpoint"]["brier"]["teacher"]-.15895664739478957)<1e-12
(here/"scores.json").write_text(json.dumps(report,indent=2)+"\n")
for k,v in report.items():print(k,v['brier'],v['gain_vs_teacher']['combined'])
