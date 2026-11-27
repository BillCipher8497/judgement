import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
import sys,json,time,importlib.util
from fractions import Fraction as F
TASK=Path(__file__).resolve().parent;R=TASK.parent
sys.path.insert(0,str(R/'N22'));import study22 as W
S=W.S;np=S.B.np
sys.path.insert(0,str(R/'N25'))
def module(name,p):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
C=module('n27_frozen_primal_helpers',R/'N25/run.py')
I=module('n27_frozen_independent_intervals',R/'N25/verify.py')
from scipy.linalg import qr
from scipy.optimize import minimize
from scipy.special import logsumexp
from intervals import bounds
TAGS=W.TAGS;BASES={'screen':2470000000,'confirmation':2480000000};DOMAIN=0x4e57
save=S.save;sha=S.sha;stamp=S.stamp;check=S.check
def log(msg):S.log(TASK,msg)
def eligible(tag,d):
    from reference import legal
    g=S.B.game(tag);old=json.loads((S.ROUND12/'N11/results'/tag/'selection.json').read_text());exclude=set(old['indices'])
    exclude|={int(p.stem) for p in (S.ROUND12/'N6/results'/tag).glob('*.json') if p.stem.isdigit()}
    groups={h:[] for h in range(4)}
    for kid,key in enumerate(d['keys']):
        if kid in exclude or d['reach_count'][kid]<2:continue
        actor,hand,hist=S.B.decode(key)
        if len(hist)-4!=actor:continue
        trick=list(enumerate(hist[4:]))
        if len(legal(g,hand,trick))>=2:groups[actor].append(kid)
    return groups,sorted(exclude)
def selection(data):
    chosen={};population={}
    for ti,tag in enumerate(TAGS):
        groups,exclude=eligible(tag,data[tag]);assert all(len(v)>=32 for v in groups.values()),'Not enough fresh eligible keys'
        population[tag]={'eligible_by_actor':groups,'excluded':exclude};used=set()
        for stage,base in BASES.items():
            by={}
            for actor,ids in groups.items():
                available=[i for i in ids if i not in used];address=[base,DOMAIN,ti,actor];rng=np.random.default_rng(address);values=list(map(int,rng.choice(available,16,replace=False)));by[actor]={'indices':values,'address':address};used.update(values)
            chosen.setdefault(stage,{})[tag]={'by_actor':by,'indices':[i for row in by.values() for i in row['indices']]}
    return chosen,population
def fit(owners,posterior,Q):
    import math
    Wn,U=owners.shape;features=np.array([[(row[c]==k) for c in range(U) for k in range(3)] for row in owners],float);target=features[posterior].mean(0)
    def objective(theta):
        energy=features@theta;z=logsumexp(energy);p=np.exp(energy-z);return float(z-theta@target-math.log(len(posterior))),features.T@p-target
    result=minimize(objective,np.zeros(3*U),jac=True,method='L-BFGS-B',options={'maxiter':2000,'gtol':1e-12,'ftol':1e-16});cost,grad=objective(result.x);energy=features@result.x;p=np.exp(energy-logsumexp(energy));values=p@Q;choice=int(np.flatnonzero(values>=values.max()-1e-10)[0])
    return {'theta':result.x.tolist(),'probabilities':p.tolist(),'KL_numeric':cost,'moment_residual_numeric':float(np.max(np.abs(grad))),'optimizer_success':bool(result.success),'message':str(result.message),'iterations':int(result.nit),'choice_index':choice,'predicted_values':values.tolist(),'ambiguous':sorted(map(float,values))[-1]-sorted(map(float,values))[-2]<1e-6}
def certify(owners,post,Q,fit):
    Wn,U=owners.shape;truth=[F(sum(int(v) for v in Q[post,a]),len(post)) for a in range(Q.shape[1])];choice=fit['choice_index'];best=max(truth);relevant=min(truth)<best
    record={'true_values_exact':list(map(str,truth)),'decision_relevant':relevant,'selected_action':choice,'numeric_true_regret_exact':str(best-truth[choice]),'classification':'indifferent' if not relevant else 'uncertified'}
    if not relevant:return record
    A=[[1]*Wn]+[[int(w[c]==k) for w in owners] for c in range(U) for k in range(3)];b=[F(sum(row[int(i)] for i in post),len(post)) for row in A];P=[F(0)]*Wn
    for i in post:P[int(i)]=F(1,len(post))
    raw=np.array(fit['probabilities']);_,rr,piv=qr(np.array(A,float)*np.sqrt(raw+1e-30),mode='economic',pivoting=True);rank=int(np.sum(np.abs(np.diag(rr))>1e-10));cols=list(map(int,piv[:rank]));base=[F(round(float(x)*10**12),10**12) for x in raw];attempts=[];q=None
    for alpha in (F(0),F(1,10000),F(1,100),F(1)):
        candidate=[(1-alpha)*v+alpha*p for v,p in zip(base,P)];res=[v-sum((F(a)*p for a,p in zip(row,candidate)),F(0)) for row,v in zip(A,b)];cor=C.exact_solve([[row[j] for j in cols] for row in A],res)
        if cor is not None:
            for j,z in zip(cols,cor):candidate[j]+=z
        good=cor is not None and C.feasible(A,b,candidate);attempts.append({'alpha_exact':str(alpha),'feasible':good})
        if good:q=candidate;break
    assert q is not None;theta=list(map(F,fit['theta']));energies=[sum((theta[3*c+int(k)] for c,k in enumerate(w)),F(0)) for w in owners];target=sum((energies[int(i)] for i in post),F(0))/len(post)
    correct=truth[choice]==best;others=[i for i,v in enumerate(truth) if (v<best if correct else v==best)];contrasts=[[F(int(row[choice])-int(row[i])) for row in Q] for i in others];gap,values=bounds(energies,q,target,contrasts);checks=[]
    for i,d,(lo,hi) in zip(others,contrasts,values):
        width=max(d)-min(d);passed=lo>0 and 2*lo*lo>width*width*gap[1];checks.append({'other_action':i,'range_exact':str(width),'lower_exact':str(lo),'upper_exact':str(hi),'certified':passed})
    if all(c['certified'] for c in checks):
        record['classification']='certified safe' if correct else 'certified inferior ideal preference'
        record['ideal_regret_lower_bound_exact']='0' if correct else str(min(best-v for v in truth if v<best))
    record.update(q_exact=list(map(str,q)),attempts=attempts,entropy_gap_lower_exact=str(gap[0]),entropy_gap_upper_exact=str(gap[1]),comparisons=checks)
    return record
