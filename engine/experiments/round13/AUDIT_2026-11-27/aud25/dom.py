import json, numpy as np
from pathlib import Path
R13=Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments\round13")
rows=json.load(open('out.json')); n=0
for r in rows:
  if not r['relevant']: continue
  f=np.load(R13/'N22/results'/r['tag']/f"{r['key']:07d}.npz"); Q=f['Q'].astype(int); c=r['chosen']
  for x in r['comparisons']:
    d=Q[:,c]-Q[:,x['i']]; n+=1
    print(r['tag'],r['key'],'vs',x['i'],'min d on F',d.min(),'max',d.max(),'pointwise>=0' if d.min()>=0 else 'MIXED SIGN')
print(n)
