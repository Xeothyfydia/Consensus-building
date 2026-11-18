"""Download immutable BTF-3 inputs with streaming hash verification. No credentials."""
import hashlib
from pathlib import Path
import urllib.request
REVISION='dab8b6c08757dbfcd72a94e85908bd726e8f1a40'
FILES={'btf3_binary_questions_and_forecasts.parquet':'19426148d7445c09af212fd7d92a97b030885f847cedbf1032d63e02211bba7f','scraped_pages.parquet':'61115180017786a0f601edfa0f77b19bbfc622d9adaeb6325590a9833c006f11'}
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  while chunk:=f.read(1024*1024):h.update(chunk)
 return h.hexdigest()
def main():
 root=Path(__file__).resolve().parent/'work/btf3';root.mkdir(parents=True,exist_ok=True)
 for name,expected in FILES.items():
  path=root/name
  if path.exists() and digest(path)==expected:print(name,'verified cached');continue
  tmp=path.with_suffix('.partial')
  try:
   request=urllib.request.Request(f'https://huggingface.co/datasets/futuresearch-ai/BTF-3/resolve/{REVISION}/{name}',headers={'User-Agent':'Consensus-building-research/1.0'})
   with urllib.request.urlopen(request,timeout=90) as response,tmp.open('wb') as out:
    while chunk:=response.read(1024*1024):out.write(chunk)
   if digest(tmp)!=expected:raise ValueError(f'Hash mismatch for {name}')
   tmp.replace(path);print(name,'downloaded and verified')
  finally:tmp.unlink(missing_ok=True)
if __name__=='__main__':main()
