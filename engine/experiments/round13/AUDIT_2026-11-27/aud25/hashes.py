import json,hashlib,os,datetime,subprocess
from pathlib import Path
import numpy as np
os.chdir(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments\round13")
d=json.load(open('N25/results/sources.json'))
bad=[p for g in d.values() for p,v in g.items() if hashlib.sha256(Path(p).read_bytes()).hexdigest()!=v]
print('hash mismatches now',len(bad))
sep=os.sep+'N24'+os.sep
n24=[p for p in d['inputs'] if sep in p]
print('N24 inputs hashed',len(n24))
# compare to git HEAD blobs
root=Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research")
mism=0
for p in n24:
    rel=Path(p).relative_to(root).as_posix()
    blob=subprocess.run(['git','-C',str(root),'show','HEAD:'+rel],capture_output=True).stdout
    if hashlib.sha256(blob).hexdigest()!=d['inputs'][p]: mism+=1
print('N24 inputs vs HEAD blob mismatches',mism)
mt=lambda p:datetime.datetime.utcfromtimestamp(os.path.getmtime(p)).isoformat()
print('N24 inputs max mtime',max(mt(p) for p in n24))
allf=[p for p in Path('N24').rglob('*') if p.is_file()]
print('N24 all files',len(allf),'latest mtime',max(mt(p) for p in allf))
print('N22 selection mtime',mt('N22/results/selection.json'))
print('N25 PROTOCOL',mt('N25/PROTOCOL.md'),'run.py',mt('N25/run.py'))
rs=list(Path('N25/results').glob('*/*.json'))
print('N25 records',len(rs),min(mt(p) for p in rs),max(mt(p) for p in rs))
for tag,k in (('S3R4n3_t0',653),('S3R4n3_t-1',494948)):
    o=np.load(f'N22/results/{tag}/{k:07d}.npz')['owners'].astype(int)
    j=json.load(open(f'N24/results/{tag}/{k:07d}_default.json'));th=np.array(j['theta'])
    e=th[3*np.arange(9)[None,:]+o].sum(1);q=np.exp(e-e.max());q/=q.sum()
    print(tag,k,'max|N24 prob - own Qtheta|',np.abs(q-np.array(j['probabilities'])).max())
