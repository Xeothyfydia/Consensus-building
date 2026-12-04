import json,os
DROP={'Financials','Climate and Weather','Sports','Crypto','Commodities','Mentions'}
S={x['ticker'] for x in json.load(open('../fb2/series_keep.json')) if x.get('category') not in DROP}
D=set()
for f in ('ksweep_done.txt','ksweep2_done.txt','ksweep3_done.txt','ksweep4_done.txt'):
    if os.path.exists(f): D|=set(open(f).read().split())
print(len(S),len(S&D),len(S-D))
