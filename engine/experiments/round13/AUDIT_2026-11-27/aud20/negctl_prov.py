import json, hashlib, numpy as np
from fractions import Fraction as Fr
from pathlib import Path
EXP = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments")
tag='S2R4n2_t0'; kid=19
with np.load(EXP/'round12/N9/results'/tag/'data.npz') as z: d={k:z[k] for k in z.files}
j=list(d['ids']).index(kid); a,b=map(int,d['card_offset'][j:j+2]); f,k=map(int,d['owner_offset'][j:j+2]); r,s=map(int,d['reach_offset'][j:j+2])
U=b-a; Fm=d['owners'][f:k].reshape(-1,U).astype(int); post=d['posterior'][r:s]; cnt=int(d['count'][j]); W=len(Fm)
Q=np.load(EXP/'round12/N12/results'/tag/f'{kid:07d}.npz')['Q'].astype(int); dv=[int(q[1]-q[0]) for q in Q]
A=[[1]*W]; bb=[Fr(1)]
for u in range(U):
    for o in range(3):
        row=[int(Fm[w,u]==o) for w in range(W)]; A.append(row); bb.append(Fr(sum(row[i] for i in post),cnt))
def check(x,y,c):
    pf = all(v>=0 for v in x) and all(sum(a_*x_ for a_,x_ in zip(rw,x))==bi for rw,bi in zip(A,bb))
    df = all(sum(A[r][w]*y[r] for r in range(len(A)))<=c[w] for w in range(W))
    gap = sum(ci*xi for ci,xi in zip(c,x)) - sum(bi*yi for bi,yi in zip(bb,y))
    return pf, df, gap
cm=json.loads((EXP/'round13/N20/results'/tag/f'{kid:07d}_min.json').read_text())
cx=json.loads((EXP/'round13/N20/results'/tag/f'{kid:07d}_max.json').read_text())
xmin=[Fr(0)]*W; [xmin.__setitem__(int(i),Fr(v)) for i,v in cm['primal'].items()]
xmax=[Fr(0)]*W; [xmax.__setitem__(int(i),Fr(v)) for i,v in cx['primal'].items()]
y=[Fr(v) for v in cm['dual']]
print('genuine min cert', check(xmin,y,dv))
print('feasible nonoptimal primal (max vertex) in min LP', check(xmax,y,dv))
y2=list(y); y2[0]+=1
print('perturbed dual y0+1', check(xmin,y2,dv))
# provenance: N20 sources.json input hashes vs current files
src=json.loads((EXP/'round13/N20/results/sources.json').read_text())
sha=lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
bad=[p for p,h in src['inputs'].items() if sha(p)!=h]
n19=[p for p in src['inputs'] if 'N19' in p]
print('inputs', len(src['inputs']), 'N19 inputs', len(n19), 'hash mismatches now', len(bad), bad[:3])
print('sources mismatches now', sum(sha(p)!=h for p,h in src['sources'].items()))
