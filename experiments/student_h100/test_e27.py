"""CPU scoring checks using placeholder predictions."""
import json
import numpy as np
import e27

sets,h=e27.prepare()
assert h=='89a3d1ba1d35af3a63b98871d48afb932a225ecfb48e0c3fea6d8333fc56486a'
predictions={k:np.zeros((len(rows),4)) for k,rows in sets.items()}
predictions['near'][0,1]=.5
predictions['natural'][0,0]=np.nan
r=e27.score(sets,predictions)
assert r['overall']['common']==498
assert r['extreme']['n']==141
assert r['other_upper']['n']==15
assert sum(r[k]['jumps_50pp']['confidence'] for k in ('high','low'))==1
assert r['overall']['checkpoint']['gain_vs_control']['combined']==[0,0,0]
json.dumps(r,allow_nan=False)
print('CPU scoring checks passed')
