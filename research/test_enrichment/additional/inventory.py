from pathlib import Path
import gzip,json,collections
R=Path('/workspace/work/events-research')
def markets():
 return {m['ticker']:{k:m[k] for k in ('ticker','event_ticker','title','open_time','close_time','rules_primary') if k in m} for p in sorted((R/'meta').glob('*gz')) for m in json.load(gzip.open(p)) if '2026-01'<=m['open_time'] and '2026-04'<=m['close_time']<'2026-12'}
if __name__=='__main__':
 x=collections.Counter(m['event_ticker'].split('-')[0] for m in markets().values())
 print(' '.join(s+'='+str(x[s]) for s in sorted(x)))
