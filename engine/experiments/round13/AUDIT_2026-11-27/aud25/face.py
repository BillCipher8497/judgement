import json, numpy as np
from collections import Counter
from pathlib import Path
R13=Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments\round13")
rows={(r['tag'],r['key']):r for r in json.load(open('out.json'))}
sel=json.loads((R13/'N22/results/selection.json').read_text())
res=[]
for tag,s in sel.items():
  for k in s['indices']:
    f=np.load(R13/'N22/results'/tag/f'{k:07d}.npz'); o=f['owners'].astype(int); post=set(map(int,f['posterior']))
    W,U=o.shape
    pos={(c,h) for c in range(U) for h in range(3) if any(o[i,c]==h for i in post)}
    face={w for w in range(W) if all((c,o[w,c]) in pos for c in range(U))}
    r=rows[(tag,k)]
    res.append((tag,k,r['relevant'],face==post,r['q_equals_P'],r['fallback_P'],len(post),len(face)))
print('P is exactly p* (reach set == maximal face):',sum(x[3] for x in res),'of 64; relevant:',sum(x[3] for x in res if x[2]))
print('q==P:',sum(x[4] for x in res),'; relevant q==P:',sum(x[4] for x in res if x[2]))
print('q==P but P not p*:',[(x[0],x[1]) for x in res if x[4] and not x[3]])
print('P==p* but q!=P:',[(x[0],x[1]) for x in res if x[3] and not x[4]])
print('relevant non-trivial (P != p*):',[(x[0],x[1],x[6],x[7]) for x in res if x[2] and not x[3]])
