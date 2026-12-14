"""CPU tests using artificial predictions only."""
import json
import numpy as np
import e40

rows, pairs, flags, digest = e40.prepare()
assert digest=='8e21dff1d843028bde8f561ee9826efcd0e2fc3e15dff45c3536bdb4b67201c3'
assert sum(flags)==6
for hidden,visible in zip(*pairs.values()):
    assert set(hidden)=={'messages','checkpoint_id'}
    assert hidden['checkpoint_id']==visible['checkpoint_id']
    assert hidden['messages'][0]==visible['messages'][0]
    assert hidden['messages'][1]['content'].count('Crowd probability for Yes: unavailable')==1
labels=json.loads((e40.v.HERE/'validation_labels_DO_NOT_PROMPT.json').read_text())
fake={arm:{r['checkpoint_id']:abs(labels[r['event_key']]-error) for r in rows}
      for arm,error in zip(e40.ARMS,[.5,.4,.5,.2])}
out=e40.score(rows,flags,fake)
assert out['exclude_indirect']['paired']==493
for group in out.values():
    for weight in ('checkpoint','family'):
        gains=group[weight]['gain95']
        for name,expected in zip(('base','student','student_minus_base'),(.09,.21,.12)):
            assert np.allclose(gains[name],expected)
fake['student_hidden'][rows[0]['checkpoint_id']]=None
report=e40.score(rows,flags,fake)['overall']
assert report['paired']==498
assert report['parsed']['student_hidden']==498
assert np.allclose(report['checkpoint']['full_gain_bounds']['student'],
                   [.21-.25/499,.21+.75/499])
json.dumps(report,allow_nan=False)
print('CPU checks passed')
