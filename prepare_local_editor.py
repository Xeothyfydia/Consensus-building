"""Verified pre-event 7B editor. Models stay in ignored work/; CPU inference only."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import urllib.request
ROOT=Path(__file__).resolve().parent
REPO='Qwen/Qwen2.5-7B-Instruct-GGUF';REVISION='bb5d59e06d9551d752d08b292a50eb208b07ab1f'
FILES=['qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf','qwen2.5-7b-instruct-q4_k_m-00002-of-00002.gguf']
def fetch(url):
    with urllib.request.urlopen(url,timeout=90) as f:return json.load(f)
def main():
    meta=fetch('https://huggingface.co/api/models/'+REPO+'/revision/'+REVISION+'?blobs=true');assert meta['sha']==REVISION
    commit=next(c for c in fetch('https://huggingface.co/api/models/'+REPO+'/commits/'+REVISION) if c['id']==REVISION);assert commit['date']<'2026-05-01'
    folder=ROOT/'work/local-teacher'/REVISION;folder.mkdir(parents=True,exist_ok=True)
    def download(name):
        item=next(s for s in meta['siblings'] if s['rfilename']==name);path=folder/name
        if not path.exists():
            with urllib.request.urlopen('https://huggingface.co/'+REPO+'/resolve/'+REVISION+'/'+name+'?download=true',timeout=180) as response,path.with_suffix('.partial').open('wb') as out:
                while chunk:=response.read(4*1024*1024):out.write(chunk)
            path.with_suffix('.partial').replace(path)
        digest=hashlib.sha256()
        with path.open('rb') as source:
            while chunk:=source.read(4*1024*1024):digest.update(chunk)
        assert digest.hexdigest()==item['lfs']['sha256'],'Model shard hash mismatch'
        print('Verified',name,path.stat().st_size,flush=True)
        return {'file':name,'relative_local_path':str(path.relative_to(ROOT)),'bytes':path.stat().st_size,'sha256':digest.hexdigest()}
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:files=list(pool.map(download,FILES))
    manifest={'repository':REPO,'revision':REVISION,'revision_date':commit['date'],'files':files,'relative_local_path':files[0]['relative_local_path'],'file_sha256':files[0]['sha256'],'model_identity_sha256':hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest(),'quantization':'Q4_K_M, official Qwen distribution','model_identity_verified':True,'pre_event_revision_verified':True,'execution':'Local llama.cpp CPU, no inference API or model network tools','repository_metadata_url':'https://huggingface.co/api/models/'+REPO+'/revision/'+REVISION+'?blobs=true','independent_historical_archive_attestation':False,'attestation_limit':'Publisher immutable revision metadata and verified content hashes, not independent forensic attestation.','inference_api_cost_usd':0.0}
    (ROOT/'training_data/v2/editor_model_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':main()
