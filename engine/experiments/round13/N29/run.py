from pathlib import Path
from fractions import Fraction as F
import json,hashlib,time,os
from calc import product,joint
T=Path(__file__).resolve().parent;R=T.parent
BETAS=['0','1/4','1/2','1','2','4','8','16'];LAMBDAS=['0','1/100','1/20','1/10','1/4','1/2','1']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2)+'\n')
def main():
    manifest=R/'N27/results/witness_export.json';data=json.loads(manifest.read_text());assert len(data['packets'])==3
    paths=list(T.glob('*.py'))+[T/'PROTOCOL.md',manifest,R/'N27/results/verification.json',R/'N27/results/witness_algebra_verification.json']+[R/'N27/results/witnesses'/x['file'] for x in data['packets']];frozen={str(p):sha(p) for p in paths};binding=T/'results/sources.json'
    if binding.exists():assert json.loads(binding.read_text())==frozen,'Frozen source/input mismatch; never mix'
    else:save(binding,frozen)
    summary=[]
    for item in data['packets']:
        assert time.time()<float(os.environ['JUDGEMENT_JOB_DEADLINE']);p=R/'N27/results/witnesses'/item['file'];assert sha(p)==item['sha256'];w=json.loads(p.read_text());tab=w['table'];owners=tab['owners'];Q=tab['Q'];post=tab['posterior'];theta=list(map(F,w['fit']['theta']));true=[F(sum(Q[i][a] for i in post),len(post)) for a in range(len(Q[0]))];opt=[a for a,v in enumerate(true) if v==max(true)];bad=[a for a,v in enumerate(true) if v<max(true)]
        candidates=[(min(Q[i][a]-Q[i][b] for b in bad),a,i) for a in opt for i in post];margin,a,world=min(candidates,key=lambda x:(-x[0],x[1],x[2]));unary=[]
        if margin>0:
            for beta in BETAS:
                tilted=theta[:]
                for j,k in enumerate(owners[world]):tilted[3*j+k]+=F(beta)
                result=product(tilted,owners,Q,post,a,bad);result['beta']=beta;unary.append(result);save(T/'results'/item['file'],{'stage':'unary','unary':unary})
        q0=list(map(F,w['certificate']['q_exact']));P=[F(0)]*len(Q)
        for i in post:P[i]=F(1,len(post))
        mixes=[]
        for lam in LAMBDAS:
            q=[(1-F(lam))*x+F(lam)*y for x,y in zip(q0,P)];assert min(q)>=0 and sum(q)==1
            for j in range(len(owners[0])):
                for holder in range(3):assert sum((p for row,p in zip(owners,q) if row[j]==holder),F(0))==F(sum(owners[i][j]==holder for i in post),len(post))
            values,kl=joint(q,Q,post);vals=list(map(F,values));correct=max(vals[i] for i in opt)>max(vals[i] for i in bad);mixes.append({'lambda':lam,'values_exact':values,'KL_interval':kl,'exact_marginals':True,'correct_set_strict':correct})
        chosen_unary=next((r['beta'] for r in unary if r['correct_set_certified']),None);chosen_joint=next((r['lambda'] for r in mixes if r['correct_set_strict']),None);record={'source_packet':item,'true_values_exact':list(map(str,true)),'optimal_actions':opt,'inferior_actions':bad,'direction_world':world,'direction_action':a,'direction_pointwise_margin':margin,'unary':unary,'joint':mixes,'first_unary_beta':chosen_unary,'first_joint_lambda':chosen_joint,'scope':'Known targeted oracle cases, not new validation/training or globally minimum distortion.'};save(T/'results'/item['file'],record);summary.append({'file':item['file'],'unary_beta':chosen_unary,'joint_lambda':chosen_joint});save(T/'results/progress.json',summary)
    assert all(sha(p)==v for p,v in frozen.items());save(T/'results/complete.json',{'n_known_cases':3,'results':summary,'sampling_CI':None,'no_random_draws':True});print(summary,flush=True)
if __name__=='__main__':main()
