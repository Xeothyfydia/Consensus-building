# Write batch 3 outputs from a list of selected rows (private _settled/_outcome fields go only to the outcomes file).
import json,sys,os
rows,odir,manifest=json.load(open(sys.argv[1])),sys.argv[2],json.load(open(sys.argv[3]))
F=['event_key','family','market_question','market_yes_subtitle','rules_text','crowd_probability','crowd_observed_at_utc','planned_snapshot_utc','forecast_as_of_utc','review_flag']
os.makedirs(odir,exist_ok=True)
assert len({r['family'] for r in rows})==len(rows)==len({r['event_key'] for r in rows})
with open(odir+'/candidates.jsonl','w') as f:
    for r in rows:
        fl=r['review_flag'].strip('; ')
        d={k:r[k] for k in F}; d['review_flag']=(fl+'; ' if fl else '')+'Confirm the deciding event happened after forecast_as_of_utc.'
        assert 'outcome' not in json.dumps(list(d.keys()))
        f.write(json.dumps(d,ensure_ascii=False)+'\n')
with open(odir+'/outcomes_DO_NOT_PROMPT.jsonl','w') as f:
    for r in rows: f.write(json.dumps(dict(event_key=r['event_key'],outcome=r['_outcome'],settled_utc=r['_settled']))+'\n')
json.dump(manifest,open(odir+'/screen_manifest.json','w'),indent=1,ensure_ascii=False)
print(len(rows))
