import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
from pathlib import Path
import sys,json,time,hashlib,importlib.util
TASK=Path(__file__).resolve().parent;R=TASK.parent;ROOT=R.parents[2];ENGINE=ROOT/'engine'
sys.path.insert(0,str(R/'N23'))
import lib23 as L
np=L.np
BASES={'calibration':2430000000,'validation':2440000000,'resource':2490000000,'screen':2450000000,'confirmation':2460000000}
COUNTS={'calibration':8,'validation':16,'resource':2,'screen':64,'confirmation':64}
DOMAIN=0x4e56;PILOT_SECONDS=.100;BATCH=16;MAX_BATCHES=2048
save=L.save;sha=L.sha;stamp=L.stamp;check=L.check
def log(msg):
    with (TASK/'STATUS.txt').open('a',encoding='utf-8') as f:f.write(stamp()+' '+msg+'\n')
    print(msg,flush=True)
def ci(a):
    from scipy.stats import t
    a=np.asarray(a,float);n=len(a);m=float(a.mean());h=float(t.ppf(.975,n-1))*float(a.std(ddof=1))/np.sqrt(n)
    return {'mean':m,'lower':float(m-h),'upper':float(m+h),'n':n,'CI':f'paired source-game t95%df{n-1}, nominal on shared-load host'}
def addresses():
    for stage,b in BASES.items():
        for g in range(COUNTS[stage]):
            yield [b+g]
            for j in (L.ROUNDS if stage in ('calibration','validation') else range(15)):
                for stream in range(3):
                    yield [b,DOMAIN,g,j,stream] if stage in ('calibration','validation') else [b,DOMAIN,g,99,j,stream]
    for b in (2470000000,2480000000):
        for tag in range(2):
            for actor in range(4):yield [b,0x4e57,tag,actor]
def states(a):return L.states(a)
def guard(d):assert all(sha(p)==v for p,v in d.items()),'Frozen source/model changed'
def freeze():
    belief=L.FrozenBelief()
    paths=list(TASK.glob('*.py'))+[TASK/'PROTOCOL.md',TASK/'results/preflight.json']
    paths+=list((ENGINE/'judgement').rglob('*.py'))+[ENGINE/'experiments/play/common.py',R/'N23/lib23.py',R/'N23/run.py',R/'N23/verify.py']
    paths += [L.N4/p for p in ('policy.py','product.py','public_belief.py')]
    paths += [ROOT/p for p in belief.artifacts]+[L.N4.parent/'N1/belief.py',ENGINE/'experiments/phase1/results/model_ta_final.json']
    d={str(p):sha(p) for p in paths};p=TASK/'results/sources.json'
    if p.exists():assert json.loads(p.read_text())==d
    else:save(p,d)
    return d,belief

def setup(info,method,belief,lik):
    opps=[(info.seat+k)%4 for k in (1,2,3)]
    if method=='B':obj=L.HandSampler(info)
    else:
        cards,prob,_,_=belief.factors(info);caps=[info.cards_left(p) for p in opps]+[52-4*info.n_cards];obj=L.ConstraintProduct(cards,prob,caps,opps)
    bi=L.BidInformedWorlds(lik)
    def draw(rng):
        if method=='B':worlds=[obj.sample(rng) for _ in range(BATCH)];q=np.full(BATCH,np.nan)
        else:worlds,q,_=obj.draw(BATCH,rng)
        ll=bi.log_weights(info,worlds)
        return np.array([[w[p] for p in opps] for w in worlds],np.uint64),ll,q
    return opps,draw

def controlled(info,method,belief,lik,address):
    check();begin=time.perf_counter();rng=np.random.default_rng(address+[0]);opps,draw=setup(info,method,belief,lik)
    pilot=[];ticks=[]
    for batch in range(MAX_BATCHES):
        check();pilot.append(draw(rng));ticks.append(time.perf_counter()-begin)
        if ticks[-1]>=PILOT_SECONDS:break
    nb=len(pilot);pilot_sec=time.perf_counter()-begin
    rng=np.random.default_rng(address+[1]);mainstart=time.perf_counter();opps,draw=setup(info,method,belief,lik)
    main=[draw(rng) for _ in range(nb)];main_sec=time.perf_counter()-mainstart
    arrays={}
    for name,blocks in (('pilot',pilot),('main',main)):
        for k,i in [('worlds',0),('logL',1),('logq',2)]:arrays[f'{name}_{k}']=np.concatenate([v[i] for v in blocks])
    ll=arrays['main_logL'];lq=arrays['main_logq'];lw=ll if method=='B' else ll-lq;w=np.exp(lw-lw.max());w/=w.sum()
    u=float(np.random.default_rng(address+[2]).random());idx=np.minimum(np.searchsorted(np.cumsum(w),(u+np.arange(16))/16),len(w)-1)
    arrays.update(logweights=lw,weights=w,indices=idx,pilot_batch_elapsed=np.array(ticks))
    sampler_sec=time.perf_counter()-begin
    worlds=arrays['main_worlds'];unique=lambda a:len(set(tuple(map(int,r)) for r in a))
    meta={'method':method,'actual_method':method,'target':'bid L on uniform structural F','address_prefix':address,'pilot_batches':nb,'effective_M':nb*BATCH,'pilot_seconds':pilot_sec,'main_seconds':main_sec,'sampler_seconds':sampler_sec,'pilot_cap_hit':nb==MAX_BATCHES and ticks[-1]<PILOT_SECONDS,'resets':0,'fallbacks':0,'ess':float(1/np.sum(w*w)),'max_weight':float(w.max()),'unique_proposals':unique(worlds),'unique_output_worlds':unique(worlds[idx]),'unique_output_indices':len(set(map(int,idx))),'resampling_u':u,'K':16}
    return meta,arrays,[{p:int(worlds[int(i),h]) for h,p in enumerate(opps)} for i in idx]
