"""Offline validator for the interactive Claude Code replication. Python 3.8+."""
import hashlib, json, re, sys
from pathlib import Path
root = Path(__file__).resolve().parent
manifest = json.loads((root/'manifest.json').read_text(encoding='utf8'))
tasks = manifest['tasks']
expected = {f'R{i:03}_{o}' for i in range(1,500) for o in ('AB','BA')}
if len(tasks)!=998 or {t['id'] for t in tasks.values()} != expected:
    sys.exit('Invalid task set')
out = root/'ratings'
out.mkdir(exist_ok=True)
cmd = sys.argv[1] if len(sys.argv)>1 else 'status'
if cmd not in ('pilot','next','status','export'):
    sys.exit('Use pilot, next, status or export')
ratings, pending = {}, []
for name,t in tasks.items():
    packet = root/'packets'/(name+'.txt')
    if hashlib.sha256(packet.read_bytes()).hexdigest()!=t['sha256']:
        sys.exit('Packet modified: '+name)
    f = out/(name+'.txt')
    if not f.exists():
        pending.append(name)
        continue
    m = re.fullmatch(r'A:\s*([012][012X][012]{5})\s*B:\s*([012][012X][012]{5})\s*NOTE:\s*(.+)',f.read_text(encoding='utf-8-sig').strip(),re.S)
    if not m or (m[1][1]=='X')!=(m[2][1]=='X') or not m[3].strip():
        sys.exit('Invalid format. Preserve original for review and stop: '+name)
    ratings[t['id']] = dict(A=m[1],B=m[2],note=m[3].strip())
print(len(ratings),'of 998 presentations validated.')
if cmd in ('pilot','next'):
    if cmd=='next' and any(n in pending for n in list(tasks)[:4]):
        sys.exit('Finish pilot first.')
    print('Pending:', *([n for n in list(tasks)[:4] if n in pending] if cmd=='pilot' else pending[:10]))
if cmd=='export':
    if pending:
        sys.exit('Incomplete run')
    model=(root/'model.txt').read_text(encoding='utf8').strip()
    if not model or len(model)>180 or 'sk-ant-' in model:
        sys.exit('Record only the model and Claude Code version in model.txt')
    dest=root/'E28C_ClaudeCode.json'
    with dest.open('x',encoding='utf8') as stream:
        json.dump(dict(protocol='E28C-interactive-v1',model=model,sha256=manifest['input'],ratings=ratings),stream,ensure_ascii=False,indent=2)
    print(dest)
