import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import sys,json,time,hashlib
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
TASK=Path(__file__).resolve().parent;ENGINE=TASK.parents[2];N4=TASK.parents[1]/'round12/N4';ROOT=ENGINE.parent
sys.path[:0]=[str(N4),str(ENGINE)]
from policy import N4Policy,systematic
from product import ConstraintProduct
from public_belief import FrozenBelief,PublicSnapshot,detach
from judgement import Rules
from judgement.sampling import HandSampler
from judgement.engine import play_game
from judgement.bidding.model import Agent,ModelBidder
from judgement.bidding2.sampler import BidLikelihood
from judgement.policies.hybrid_bi import BidInformedWorlds
from judgement.policies.target_aware import TargetAwarePolicy
from common import M_TA

BASES={'calibration':2410000000,'validation':2420000000};DOMAIN=0x4e53
GRID=(16,32,48,64,96,128,192,256,384,512,768,1024);ROUNDS=(4,9,14,19,24);N=8

def stamp():return datetime.now(timezone.utc).isoformat()
def check():assert time.time()<float(os.environ['JUDGEMENT_JOB_DEADLINE'])
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,d):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(d,indent=2)+'\n');tmp.replace(p)
def log(msg):
    with (TASK/'STATUS.txt').open('a',encoding='utf-8') as f:f.write(stamp()+' '+msg+'\n')
    print(msg,flush=True)
def dump(info):
    s=detach(info)
    return {k:getattr(s,k) for k in ('seat','n_players','dealer','n_cards','trump','hand','bids','tricks_won','current_trick','history','trick_winners','voids','phase','cards_left_counts')}
def load(d):
    d=dict(d)
    for k in ('bids','current_trick','history'):d[k]=tuple(tuple(x) for x in d[k])
    for k in ('tricks_won','trick_winners','voids','cards_left_counts'):d[k]=tuple(d[k])
    return PublicSnapshot(**d,rules=Rules())
def states(addr):
    ss=np.random.SeedSequence(addr)
    return [ss.generate_state(4).tobytes().hex()]+[s.generate_state(4).tobytes().hex() for s in ss.spawn(5)]
def intended():
    for stage,b in BASES.items():
        for g in range(N):
            yield [b+g]
            for r in ROUNDS:
                for stream in (0,1):yield [b,DOMAIN,g,r,stream]

def ci(x):
    a=np.asarray(x,float);assert len(a)==N
    m=float(a.mean());half=2.3646242510102993*float(a.std(ddof=1))/np.sqrt(N)
    return {'mean':m,'lower':float(m-half),'upper':float(m+half),'n':N,'CI':'paired source-game t95%df7; secondary unless designated primary'}

def sample(info,method,M,belief,lik,base,g,r):
    check();start=time.perf_counter();rng=np.random.default_rng([base,DOMAIN,g,r,0]);opps=[(info.seat+k)%4 for k in (1,2,3)]
    if method=='B':
        hs=HandSampler(info);props=[hs.sample(rng) for _ in range(M)];logq=None
    else:
        cards,prob,_,_=belief.factors(info);caps=[info.cards_left(p) for p in opps]+[52-4*info.n_cards]
        cp=ConstraintProduct(cards,prob,caps,opps);props,logq,_=cp.draw(M,rng)
    proposal_sec=time.perf_counter()-start
    t=time.perf_counter();ll=BidInformedWorlds(lik).log_weights(info,props);lw=ll if method=='B' else ll-logq;likelihood_sec=time.perf_counter()-t
    t=time.perf_counter();weights=np.exp(lw-lw.max());weights/=weights.sum();resamp=np.random.default_rng([base,DOMAIN,g,r,1]);u=float(resamp.random());positions=(u+np.arange(16))/16;idx=np.minimum(np.searchsorted(np.cumsum(weights),positions),M-1);resample_sec=time.perf_counter()-t
    sec=time.perf_counter()-start
    masks=np.array([[w[p] for p in opps] for w in props],np.uint64)
    selected=[props[int(i)] for i in idx]
    uniq=lambda a:len(set(tuple(map(int,row)) for row in a))
    meta={'requested_method':method,'actual_method':method,'target':'bid-L on uniform structural F','requested_M':M,'effective_M':len(props),'K':16,'fallbacks':0,'resets':0,'ess':float(1/np.sum(weights*weights)),'max_weight':float(weights.max()),'proposal_distinct_worlds':uniq(masks),'selected_distinct_indices':len(set(map(int,idx))),'selected_distinct_worlds':uniq(masks[idx]),'resampling_u':u,'sampler_sec':sec,'proposal_sec':proposal_sec,'likelihood_sec':likelihood_sec,'resampling_sec':resample_sec,'search_sec':None,'proposal_address':[base,DOMAIN,g,r,0],'resample_address':[base,DOMAIN,g,r,1]}
    return meta,{'worlds':masks,'logL':ll,'logq':np.full(M,np.nan) if logq is None else logq,'logweights':lw,'weights':weights,'indices':idx},selected
