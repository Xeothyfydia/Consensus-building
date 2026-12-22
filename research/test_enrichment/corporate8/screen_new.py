"""Replay cached parent placement using the external screening helpers."""
import json
from pathlib import Path
import queue
import sys
sys.path.insert(0,'/workspace/work/events-research')
import screen
screen.root=Path.cwd()
for m in json.loads(Path('parent.json').read_text())['markets']:
    assert (screen.root/'candles'/(m['ticker']+'.json.gz')).exists()
    v=screen.score(m)
    p=Path(m['ticker']+'.json')
    if v:
        assert v==json.loads(p.read_text())
        print(v['event_key'],len(v['checkpoints']))
    else:
        assert not p.exists()
