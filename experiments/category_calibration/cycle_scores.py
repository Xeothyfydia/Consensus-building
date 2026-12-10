"""Score pre-2026 quote-level cycles. Prior effective move dates from central bank histories."""
import csv
import json
from datetime import date, datetime
from pathlib import Path
from urllib.request import urlopen
from collections import defaultdict
import numpy as np

here = Path(__file__).resolve().parent
# Only the most recent changes relevant to the observed quote windows are needed.
moves = {"ECB": [("2022-12-21", "tightening"), ("2023-02-08", "tightening"),
                 ("2023-09-20", "tightening"), ("2024-06-12", "easing"),
                 ("2024-10-23", "easing"), ("2025-06-11", "easing")],
         "BoE": [("2023-03-23", "tightening"), ("2023-08-03", "tightening"),
                 ("2024-08-01", "easing"), ("2025-08-07", "easing")]}
groups = defaultdict(lambda: defaultdict(list))
def add(venue, bank, meeting, stamp, p, q, y, horizon):
    day = date.fromisoformat(stamp[:10])
    prior, cycle = max((date.fromisoformat(d), v) for d, v in moves[bank] if d < stamp[:10])
    if (day-prior).days > 183:
        cycle = "pause"
    scopes = [venue]
    if venue == "Kalshi" and horizon in (7,14,28):
        scopes.append("original horizons")
    for scope in scopes:
        groups[scope,bank,cycle][meeting].append([(p-y)**2,(q-y)**2])

for r in csv.DictReader((here/"bank_cycles.csv").open()):
    bank = "BoE" if "BOE" in r["meeting"] or "ENGLAND" in r["meeting"] else "ECB"
    add("Kalshi",bank,r["meeting"],r["candle_end"],float(r["crowd"]),float(r["adjusted"]),int(r["yes"]),int(r["days"]))

# Score the hike proposition on the binary and multiple-choice contracts separately.
base = "https://api.manifold.markets/v0/"
for key, day, answer in [("Lw7IfawWk0OFMlf2QO1k","2023-05-11",None),
                         ("DcPbXerUKAOSD9zSW4wp","2023-09-21","1f1248b186b8")]:
    market = json.load(urlopen(base+"market/"+key))
    bets = json.load(urlopen(base+"bets?limit=1000&contractId="+key))
    assert len(bets)<1000 
    end = datetime.fromisoformat(day+"T11:00:00+00:00").timestamp()
    for h in (1,3,7,14,28):
        quotes = [b for b in bets if end-(h+1)*86400 < b["createdTime"]/1000 <= end-h*86400 and b.get("amount",0)>0 and (answer is None or b.get("answerId")==answer)]
        if quotes:
            b = max(quotes,key=lambda b:b["createdTime"])
            p = b["probAfter"]
            add("Manifold","BoE",key,datetime.fromtimestamp(b["createdTime"]/1000,datetime.fromisoformat("2023-05-11T11:00:00+00:00").tzinfo).isoformat(),p,np.clip(p+.02*np.sign(p-.5),0,1),int(market["resolution"]==(answer or "YES")),h)

with (here/"cycle_scores.csv").open("w") as f:
    w=csv.writer(f)
    w.writerow("venue,bank,cycle,quotes,meetings,checkpoint_gain,family_gain".split(","))
    for (v,b,c),g in sorted(groups.items()):
        means=np.array([np.mean(rows,axis=0) for rows in g.values()])
        gains=means[:,0]-means[:,1]
        sizes=[len(rows) for rows in g.values()]
        w.writerow([v,b,c,sum(sizes),len(g),round(np.average(gains,weights=sizes),6),round(np.mean(gains),6)])
