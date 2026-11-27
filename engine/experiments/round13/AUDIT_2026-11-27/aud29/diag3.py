# Post-hoc auditor diagnostic (not protocol): does ANY unary product in the same family select the true optimum at ctx 233?
import json,sys,math
from fractions import Fraction as F
from pathlib import Path
import numpy as np
R=Path(sys.argv[1]);N27=R/'N27/results'
z=np.load(N27/'confirmation/S3R4n3_t-1/0000233.npz')
Q=z['Q'].astype(int).tolist();owners=z['owners'].astype(int).tolist();post=z['posterior'].tolist()
w=json.load(open(N27/'witnesses/confirmation_S3R4n3_t-1_0000233.json'));theta=list(map(F,w['fit']['theta']))
opt=[1];bad=[0,2]
strict=[i for i in range(len(Q)) if min(Q[i][1]-Q[i][b] for b in bad)>0]
print('strict worlds',strict,[Q[i] for i in strict])
# float check with logsumexp (diagnostic only)
for wd in strict[:3]:
  for beta in [2,4,8,16,32]:
    e=[float(sum(theta[3*j+k] for j,k in enumerate(r)))+beta*sum(r[j]==owners[wd][j] for j in range(9)) for r in owners]
    s=max(e);x=[math.exp(v-s) for v in e];Z=sum(x)
    v=[sum(xi*q[a] for xi,q in zip(x,Q))/Z for a in range(3)]
    print(wd,beta,[round(t,4) for t in v],'ok' if v[1]>max(v[0],v[2]) else '')
