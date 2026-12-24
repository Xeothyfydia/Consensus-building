"""Pull TEACHER_FACTS parts out of this session's transcript; keyed by row id (later message wins)."""
import json, re
from pathlib import Path
out = Path('/home/user/Consensus-building/experiments/crowd_mistakes/teacher_facts/raw'); out.mkdir(parents=True, exist_ok=True)
rows, parts, bad = {}, [], 0
for line in open('/root/.claude/projects/-home-user/64032baa-d101-5e6a-8266-da11f472f34e.jsonl', encoding='utf-8'):
    if 'TEACHER_FACTS part' not in line:
        continue
    o = json.loads(line)
    if o.get('type') == 'assistant':
        continue
    c = o.get('message', {}).get('content')
    texts = [c] if isinstance(c, str) else [x.get('text', '') if isinstance(x.get('text'), str) else str(x.get('content', '')) for x in (c or []) if isinstance(x, dict)]
    for t in texts:
        for m in re.finditer(r'TEACHER_FACTS part (\d+)\s*\n(.*?)(?=</cross-session-message>|TEACHER_FACTS part|\Z)', t, re.S):
            n = 0
            for l in m.group(2).splitlines():
                l = l.strip()
                if not l.startswith('{"id"'):
                    continue
                try:
                    r = json.loads(l)
                except Exception:
                    bad += 1; continue
                rows[r['id']] = r; n += 1
            if n: parts.append((int(m.group(1)), n))
# corrections sent by the gatherer
if 'qt092' in rows:
    for d in rows['qt092']['data']:
        if d.get('note') and 'close 398.04' in d['note']:
            d['note'] = d['note'].replace('close 312.32', 'close 317.32')
ids = sorted(rows)
(out / 'teacher_facts_raw.jsonl').write_text(''.join(json.dumps(rows[i], ensure_ascii=False) + '\n' for i in ids), encoding='utf-8')
print('parts', parts, 'rows', len(ids), 'bad', bad, 'range', ids[:1], ids[-1:])
