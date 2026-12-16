"""Optional local re-screen from captured metadata and candles. Never request labels."""
import json,sys,queue
from pathlib import Path
sys.path.insert(0,'/workspace/work/events-research')
import screen
screen.root=Path.cwd()
for p in sorted(Path.cwd().glob('KXNAMEDSTORM*.meta')):
    m=json.loads(p.read_text())
    assert (screen.root/'candles'/(m['ticker']+'.json.gz')).exists()
    score=screen.score(m)
    assert score==json.loads(p.with_suffix('.json').read_text()),p
    print(score['event_key'],len(score['checkpoints']))
