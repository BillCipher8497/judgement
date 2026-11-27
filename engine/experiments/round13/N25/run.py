import json
import sys
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from scipy.linalg import qr
TASK=Path(__file__).resolve().parent
sys.path.insert(0,str(TASK.parent/'N20'))
import study as S
from intervals import bounds

def exact_solve(A,b):
    rows=[[F(v) for v in row]+[v] for row,v in zip(A,b)]
    n=len(A[0]); top=0; piv=[]
    for c in range(n):
        p=next((i for i in range(top,len(rows)) if rows[i][c]),None)
        if p is None: continue
        rows[top],rows[p]=rows[p],rows[top]
        a=rows[top][c];rows[top]=[v/a for v in rows[top]]
        for i in range(len(rows)):
            if i!=top and rows[i][c]:
                a=rows[i][c];rows[i]=[x-a*y for x,y in zip(rows[i],rows[top])]
        piv.append(c);top+=1
    if any(not any(row[:n]) and row[-1] for row in rows): return None
    ans=[F(0)]*n
    for i,c in enumerate(piv): ans[c]=rows[i][-1]
    return ans

def feasible(A,b,q):
    return min(q)>=0 and all(sum((F(a)*p for a,p in zip(row,q)),F(0))==v for row,v in zip(A,b))

def main():
    out=TASK/'results';out.mkdir(exist_ok=True)
    source=TASK.parent/'N22/results'
    selection=json.loads((source/'selection.json').read_text())
    inputs=[source/'selection.json',source/'verification.json',TASK.parent/'N24/results/verification.json']
    inputs += [p for tag,s in selection.items() for k in s['indices'] for p in (source/tag/f'{k:07d}.npz',TASK.parent/'N24/results'/tag/f'{k:07d}_default.json')]
    frozen=S.freeze(out,[TASK/p for p in ('PROTOCOL.md','BOUND_PENDING_EXTERNAL.md','intervals.py','run.py','verify.py','self_check.py')],inputs)
    counts={'contexts':0,'relevant':0,'certified_relevant':0,'uncertified_relevant':0,'indifferent':0,'fallback_P':0}
    for tag,sel in selection.items():
        for kid in sel['indices']:
            S.check();S.guard(frozen)
            t=S.B.load(source/tag/f'{kid:07d}.npz');owners=t['owners'];post=t['posterior'];Q=t['Q'];W,U=owners.shape
            old=json.loads((TASK.parent/'N24/results'/tag/f'{kid:07d}_default.json').read_text())
            A=[[1]*W]+[[int(w[c]==k) for w in owners] for c in range(U) for k in range(3)]
            b=[F(sum(row[int(i)] for i in post),len(post)) for row in A]
            P=[F(0)]*W
            for i in post:P[int(i)]=F(1,len(post))
            raw=np.array(old['probabilities']);_,rr,piv=qr(np.array(A,float)*np.sqrt(raw+1e-30),mode='economic',pivoting=True)
            rank=int(np.sum(np.abs(np.diag(rr))>1e-10));cols=list(map(int,piv[:rank]))
            base=[F(round(float(x)*10**12),10**12) for x in raw]
            attempts=[]; chosen=None
            for alpha in (F(0),F(1,10000),F(1,100),F(1)):
                q=[(1-alpha)*v+alpha*p for v,p in zip(base,P)]
                residual=[v-sum((F(a)*p for a,p in zip(row,q)),F(0)) for row,v in zip(A,b)]
                correction=exact_solve([[row[j] for j in cols] for row in A],residual)
                if correction is not None:
                    for j,d in zip(cols,correction):q[j]+=d
                ok=correction is not None and feasible(A,b,q)
                attempts.append({'alpha_exact':str(alpha),'accepted':ok,'minimum_q_exact':str(min(q))})
                if ok:chosen=q;break
            assert chosen is not None
            theta=list(map(F,old['theta']))
            energies=[sum((theta[3*c+int(k)] for c,k in enumerate(w)),F(0)) for w in owners]
            target=sum((energies[int(i)]/len(post) for i in post),F(0))
            truth=[F(sum(int(v) for v in Q[post,a]),len(post)) for a in range(Q.shape[1])]
            inferior=[a for a,v in enumerate(truth) if v<max(truth)]
            action=int(old['choice_index']); assert truth[action]==max(truth)
            contrasts=[[F(int(v[action])-int(v[i])) for v in Q] for i in inferior]
            gap,values=bounds(energies,chosen,target,contrasts)
            checks=[]
            for i,d,(l,u) in zip(inferior,contrasts,values):
                width=max(d)-min(d)
                passed=l>0 and 2*l*l>width*width*gap[1]
                checks.append({'inferior_action_index':i,'range_exact':str(width),'contrast_lower_exact':str(l),'contrast_upper_exact':str(u),'certified':passed})
            certified=bool(inferior) and all(c['certified'] for c in checks)
            record={'tag':tag,'key_id':kid,'n_worlds':W,'n_reach':len(post),'q_exact':list(map(str,chosen)), 'attempts':attempts,
                    'true_values_exact':list(map(str,truth)),'selected_action':action,'entropy_gap_lower_exact':str(gap[0]),'entropy_gap_upper_exact':str(gap[1]),'comparisons':checks,'decision_relevant':bool(inferior),'certified_relevant':certified}
            S.save(out/tag/f'{kid:07d}.json',record)
            counts['contexts']+=1;counts['relevant']+=bool(inferior);counts['indifferent']+=not inferior
            counts['certified_relevant']+=certified;counts['uncertified_relevant']+=bool(inferior) and not certified
            counts['fallback_P']+=attempts[-1]['alpha_exact']=='1'
            S.save(out/'progress.json',{'utc':S.stamp(),'counts':counts})
    S.full_input_check(frozen);S.save(out/'complete.json',{'utc':S.stamp(),'counts':counts,'sampling_CI':None,'scope':'Finite entropy/decision certificates pending external audit; uncertified is not wrong.'})
    print(counts,flush=True)

if __name__=='__main__':main()
