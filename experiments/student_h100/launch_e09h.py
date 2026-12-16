"""Run from the prepared A40 environment."""
import os, sys, shutil, subprocess
from pathlib import Path
assert sys.executable.startswith('/opt/political-9b/env/')
os.environ['HF_HOME']='/opt/political-9b/hf'
import torch
print(torch.cuda.get_device_name(), round(torch.cuda.mem_get_info()[0]/2**30,1),'GiB free')
assert 'A40' in torch.cuda.get_device_name() and torch.cuda.mem_get_info()[0]>12*2**30
target=Path('/opt/political-9b/e24-peft')
uv=shutil.which('uv') or '/opt/political-9b/tools/bin/uv'
if not (target/'peft/__init__.py').exists():
    subprocess.run([uv,'pip','install','--python',sys.executable,'--target',str(target),'--no-deps','peft==0.19.1'],check=True,env=dict(os.environ,UV_CACHE_DIR='/opt/political-9b/uv'))
sys.path.insert(0,str(target))
sys.path.insert(0,str(Path.home()/'Consensus-a40-e09h/experiments/student_h100'))
import a40_e09h as study, peft
assert peft.__version__=='0.19.1'
print(len(study.prepare()),'eligible checkpoints')
study.run(smoke=True)
study.run(smoke=False)
study.report()
