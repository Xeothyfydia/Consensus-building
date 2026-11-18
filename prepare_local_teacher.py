"""Download and verify a pre-event immutable teacher revision. No inference API.
Weights stay under ignored work/. Pin all model files; never trust remote model code.
"""
import hashlib
import json
from pathlib import Path
import urllib.request
ROOT=Path(__file__).resolve().parent
REPO='Qwen/Qwen2.5-0.5B-Instruct'
REVISION='7ae557604adf67be50417f59c2c2f167def9a775'
FILES=['config.json','generation_config.json','tokenizer.json','tokenizer_config.json','vocab.json','merges.txt','model.safetensors']
DEST=ROOT/'work/local-teacher'/REVISION

def get(url):
    with urllib.request.urlopen(url,timeout=90) as f:return json.load(f)

def main():
    meta=get('https://huggingface.co/api/models/'+REPO+'/revision/'+REVISION+'?blobs=true')
    assert meta['sha']==REVISION
    commits=get('https://huggingface.co/api/models/'+REPO+'/commits/'+REVISION)
    commit=next(c for c in commits if c['id']==REVISION)
    if commit['date']>='2026-05-01':raise RuntimeError('Revision is not pre-event')
    DEST.mkdir(parents=True,exist_ok=True);records=[]
    for name in FILES:
        item=next(s for s in meta['siblings'] if s['rfilename']==name);path=DEST/name
        if not path.exists():
            url='https://huggingface.co/'+REPO+'/resolve/'+REVISION+'/'+name+'?download=true'
            temp=path.with_suffix(path.suffix+'.partial')
            with urllib.request.urlopen(url,timeout=120) as response,temp.open('wb') as out:
                while chunk:=response.read(4*1024*1024):out.write(chunk)
            temp.replace(path)
        body=path.read_bytes();sha256=hashlib.sha256(body).hexdigest()
        if item.get('lfs'):
            if sha256!=item['lfs']['sha256']:raise RuntimeError('Weight hash mismatch')
        else:
            git_hash=hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()
            if git_hash!=item['blobId']:raise RuntimeError('Git file hash mismatch')
        records.append({'file':name,'bytes':len(body),'sha256':sha256,'upstream_git_blob':item['blobId'],'expected_lfs_sha256':item.get('lfs',{}).get('sha256')})
        print('Verified',name,len(body),flush=True)
    manifest={'repository':REPO,'revision':REVISION,'revision_date':commit['date'],'model_parameters':meta['safetensors']['total'],'metadata_url':'https://huggingface.co/api/models/'+REPO+'/revision/'+REVISION+'?blobs=true','files':records,'execution':'Local CPU, local_files_only=True, trust_remote_code=False; no inference-time internet tools.','model_identity_verified':True,'pre_event_revision_verified':True,'historical_independent_archive_attestation':False,'attestation_limit':'Public repository immutable revision and verified file hashes, using repository commit metadata; not an independent forensic audit of original pretraining.','cost_policy':'No paid inference, API or cloud instance provisioning.'}
    target=ROOT/'training_data/v2';target.mkdir(exist_ok=True)
    (target/'local_model_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':main()
