"""Fetch the four KuaiSAR tables, checking integrity before retaining raw files locally."""
from pathlib import Path
import hashlib,urllib.request,shutil
root=Path(__file__).resolve().parent
data=root/'data'; data.mkdir(exist_ok=True)
def fetch(u,p,digest):
    print('Checking',p.name,flush=True)
    file=p if p.exists() else p.with_suffix('.partial')
    if file!=p:
        with urllib.request.urlopen(u,timeout=160) as src, file.open('wb') as out:shutil.copyfileobj(src,out,1<<20)
    with file.open('rb') as f: assert hashlib.file_digest(f,'sha256').hexdigest()==digest, str(file)+' changed. Inspect before use.'
    if file!=p:file.replace(p)
mirror='https://huggingface.co/datasets/valeriol29/KuaiSAR/resolve/203632263875316008858161abb322da816a7acc/'
for line in (root/'SHA256SUMS').read_text().splitlines():
    sha,filename=line.split()
    fetch(mirror+Path(filename).stem+'/train/0000.parquet',data/filename,sha)
