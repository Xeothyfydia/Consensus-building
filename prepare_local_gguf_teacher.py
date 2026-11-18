"""Verify an official, pre-event quantized model for offline CPU generation."""
import hashlib
import json
from pathlib import Path
import urllib.request
ROOT=Path(__file__).resolve().parent
REPO='Qwen/Qwen2.5-1.5B-Instruct-GGUF'
REVISION='91cad51170dc346986eccefdc2dd33a9da36ead9'
FILENAME='qwen2.5-1.5b-instruct-q4_k_m.gguf'
def fetch(url):
    with urllib.request.urlopen(url,timeout=90) as f:return json.load(f)
def main():
    meta=fetch('https://huggingface.co/api/models/'+REPO+'/revision/'+REVISION+'?blobs=true')
    assert meta['sha']==REVISION
    commit=next(c for c in fetch('https://huggingface.co/api/models/'+REPO+'/commits/'+REVISION) if c['id']==REVISION)
    assert commit['date']<'2026-05-01'
    item=next(s for s in meta['siblings'] if s['rfilename']==FILENAME)
    folder=ROOT/'work/local-teacher'/REVISION;folder.mkdir(parents=True,exist_ok=True);path=folder/FILENAME
    if not path.exists():
        with urllib.request.urlopen('https://huggingface.co/'+REPO+'/resolve/'+REVISION+'/'+FILENAME+'?download=true',timeout=120) as response,path.with_suffix('.partial').open('wb') as out:
            while chunk:=response.read(4*1024*1024):out.write(chunk)
        path.with_suffix('.partial').replace(path)
    digest=hashlib.sha256(path.read_bytes()).hexdigest()
    assert digest==item['lfs']['sha256'],'Model content hash mismatch'
    data=ROOT/'training_data/v2';data.mkdir(exist_ok=True)
    manifest={'repository':REPO,'revision':REVISION,'revision_date':commit['date'],'file':FILENAME,'file_sha256':digest,'bytes':path.stat().st_size,'relative_local_path':str(path.relative_to(ROOT)),'quantization':'Q4_K_M, official Qwen distribution','execution':'llama.cpp on local CPU; no inference API, remote model code or network tools','model_identity_verified':True,'pre_event_revision_verified':True,'repository_metadata_url':'https://huggingface.co/api/models/'+REPO+'/revision/'+REVISION+'?blobs=true','independent_historical_archive_attestation':False,'attestation_limit':'Pinned public repository revision and file hash, using publisher commit history; not an independent forensic audit.','inference_cost_usd':0.0}
    (data/'gguf_model_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print('Verified',FILENAME,digest,commit['date'],flush=True)
if __name__=='__main__':main()
