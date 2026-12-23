"""Render the published family Brier comparisons from the replay tables."""
from pathlib import Path
import pandas as pd
root=Path(__file__).resolve().parent
def read(name):
    return pd.read_csv(root/'data'/(name+'.csv'))
a=read('effects')
k=read('kd')
labels={'full':'All evidence','E09R':'Gated'}
for method in ['full','E09R']:
    for i in range(1,6):
        labels[method+'_cap'+(str(i) if i<5 else '')]=labels[method]+f' + {i} pp'
with pd.ExcelWriter(root/'tables/Students-13.xlsx',engine='xlsxwriter') as writer:
    b=writer.book
    top=b.add_format(dict(bg_color='#13334A',font_color='white',bold=True,font_size=14,valign='vcenter'))
    head=b.add_format(dict(bg_color='#11685F',font_color='white',bold=True,text_wrap=True,valign='vcenter'))
    mark=b.add_format(dict(bg_color='#FFE6A4',bold=True))
    guide=b.add_worksheet('Read first')
    guide.set_column(0,0,104)
    for i,line in enumerate([
        'Forecasting accuracy   /   13 student configurations',
        'Conservative prompts, equal weight per configuration and event family. Validation covers 324 checkpoints in 30 families. Test covers 149 checkpoints in 34 families.',
        '2B is the original Qwen3.5-2B KD student. G, Q and L denote Gemma 3 4B, Qwen3.5-4B and Llama 3.2 3B. Suffixes 1–4 indicate original KD, original OAKD, revised KD and revised OAKD respectively.',
        'A positive reduction means lower mean Brier error. Gain is the absolute difference in Brier. The improved count refers to configurations or matched pairs. Invalid answers use the crowd forecast.',
        'KD sheets compare KD (before) with OAKD (after). Llama both averages two pairs. All matched averages six pairs and excludes the unmatched 2B configuration.',
        'Confidence intervals resample families jointly 10,000 times with seed 42. Highlighted flags indicate pointwise 95% intervals excluding zero in either direction. No correction for multiple comparisons.',
        'The sensitivity sheet repeats three borderline validation intervals with 200,000 draws. The L4 versus L3 lower bound changes sign. These exploratory analyses use the same forecasts.',
        'The adaptive cap limits shifts to 0.04 × maximum pp × p(1−p) around crowd probability p. A 5 pp cap reaches 5 percentage points at p = 0.5.']):
        guide.write(i,0,line,top if not i else b.add_format(dict(text_wrap=True,valign='vcenter',bg_color='#E8F4F2' if i%2 else '#F3F6F9')))
        guide.set_row(i,43)
    def sheet(name,title,d):
        d=d.rename(columns=labels).replace(labels)
        d=d.rename(columns={'reduction_pct':'Reduction','pct_low':'Reduction low','pct_high':'Reduction high','low':'Gain low','high':'Gain high','significant':'CI excludes 0'})
        d.to_excel(writer,sheet_name=name,startrow=2,index=False)
        s=writer.sheets[name]
        s.merge_range(0,0,0,len(d.columns)-1,title,top)
        s.set_row(0,30);s.set_row(2,34);s.freeze_panes(3,2);s.autofilter(2,0,len(d)+2,len(d.columns)-1)
        for j,col in enumerate(d.columns):
            fmt='0.00"%"' if col.startswith('Reduction') else '0.00000000' if d[col].dtype.kind=='f' else 'General'
            s.set_column(j,j,32 if col=='validation' else 23 if col in ['method','baseline','group'] else 16,b.add_format({'num_format':fmt}))
            s.write(2,j,col.replace('_',' ').capitalize(),head)
            if col=='CI excludes 0':s.conditional_format(3,j,len(d)+2,j,dict(type='cell',criteria='==',value='"yes"',format=mark))
    sheet('Main effects','13 configurations   /   average strategy effects',a[a.method.isin(['E09R','full_cap','E09R_cap'])])
    sheet('Llama KD','Llama 3.2 3B   /   KD versus OAKD, conservative',k[(k.prompt=='conservative')&(k.group!='All matched')])
    sheet('Cap sweep','13 configurations   /   all strategies and 1–5 pp caps',a)
    sheet('Training','Matched training effects   /   all available pairs and Llama prompts',k)
    sheet('Model scores','Family Brier   /   conservative prompting',read('models').set_index(['split','configuration']).reset_index())
    sheet('Llama checks','Llama scores   /   both weighting methods and parse counts',read('llama'))
    sheet('Individual','Paired strategy effects by configuration',read('individual'))
    sheet('Sensitivity','Validation   /   200,000 draws',read('sensitivity200k'))
