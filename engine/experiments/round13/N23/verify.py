"""Independent density DP, scalar SIR/diversity, cluster/gate reader."""
import os
for thread_var in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[thread_var]='1'
import math,json
from functools import lru_cache
from scipy.stats import t as student_t
from lib23 import TASK,ROOT,N4,ENGINE,BASES,N,GRID,ROUNDS,DOMAIN,np,load,sha,save,check,log,FrozenBelief,BidLikelihood,BidInformedWorlds,M_TA,Rules

def scalar_ci(a):
    assert len(a)==N
    mean=math.fsum(a)/N;sd=math.sqrt(math.fsum((x-mean)**2 for x in a)/(N-1));half=float(student_t.ppf(.975,N-1))*sd/math.sqrt(N)
    return mean,mean-half,mean+half
def compare_ci(a,saved):
    result=scalar_ci(a)
    assert saved['n']==N
    for k,v in zip(('mean','lower','upper'),result):assert abs(saved[k]-v)<1e-10*(1+abs(v))

def partition(prob,caps):
    @lru_cache(None)
    def dp(pos,remaining):
        if pos==len(prob):return 0. if not any(remaining) else -math.inf
        values=[]
        for h in range(4):
            if remaining[h] and prob[pos,h]>0:
                rem=list(remaining);rem[h]-=1;tail=dp(pos+1,tuple(rem))
                if math.isfinite(tail):values.append(math.log(float(prob[pos,h]))+tail)
        if not values:return -math.inf
        m=max(values);return m+math.log(math.fsum(math.exp(v-m) for v in values))
    return dp(0,tuple(caps))

def main():
    frozen=json.loads((TASK/'results/sources.json').read_text());assert all(sha(p)==v for p,v in frozen.items())
    belief=FrozenBelief();lik=BidLikelihood(M_TA,Rules(),eps=.02);sampler=BidInformedWorlds(lik);checked=0;world_count=0;cache={};by_stage={}
    from judgement.cards import FULL_DECK,SUIT_MASK
    from judgement.state import state_from_info
    for stage in ('calibration','validation'):
        folder=TASK/'results'/stage
        if not folder.exists():continue
        rows=[]
        for g in range(N):
            source=folder/f'{g:02d}';snaps=json.loads((source/'snapshots.json').read_text());assert snaps['hero']==g%4 and snaps['seed']==BASES[stage]+g
            assert set(s['round_index'] for s in snaps['snapshots']) | set(snaps['missing_round_indices']) == set(ROUNDS)
            for s in snaps['snapshots']:
                r=s['round_index'];info=load(s['info']);assert info.trump==-1 and info.seat==g%4 and info.hand.bit_count()<=3 and int(s['legal']).bit_count()>1
                opps=[(info.seat+k)%4 for k in (1,2,3)];played=0
                for _,c in info.history:played|=1<<c
                unknown=FULL_DECK&~(played|info.hand)
                cards,prob,_,_=belief.factors(info);assert sum(1<<int(c) for c in cards)==unknown
                caps=[info.cards_left(p) for p in opps]+[52-4*info.n_cards];logZ=partition(prob,caps);assert math.isfinite(logZ)
                for path in sorted(source.glob(f'r{r:02d}_*.json')):
                    check();rec=json.loads(path.read_text());assert rec['raw_sha256']==sha(path.with_suffix('.npz')) and rec['snapshot_sha256']==sha(source/'snapshots.json')
                    assert rec['actual_method']==rec['requested_method'] and rec['fallbacks']==rec['resets']==0
                    with np.load(path.with_suffix('.npz'),allow_pickle=False) as raw: a={k:raw[k].copy() for k in raw.files}
                    M=rec['effective_M'];assert M==rec['requested_M']==len(a['worlds']);worlds=[]
                    for masks in a['worlds']:
                        seen=0;world={}
                        for p,mask in zip(opps,masks):
                            mask=int(mask);assert not mask&~unknown and not mask&seen and mask.bit_count()==info.cards_left(p)
                            for suit in range(4):
                                if int(info.voids[p])>>suit&1:assert not mask&SUIT_MASK[suit]
                            seen|=mask;world[p]=mask
                        worlds.append(world)
                    # Replay all selected worlds through legal public history (not a true-state input).
                    for idx in set(map(int,a['indices'])):state_from_info(info,worlds[idx])
                    ll=[]
                    for start in range(0,M,37):ll.extend(map(float,sampler.log_weights(info,worlds[start:start+37])))
                    assert max(abs(x-float(y)) for x,y in zip(ll,a['logL']))<1e-9
                    logweights=[]
                    for i,w in enumerate(worlds):
                        if rec['actual_method']=='C':
                            value=0.
                            for j,c in enumerate(cards):
                                h=next((h for h,p in enumerate(opps) if w[p]>>int(c)&1),3);assert prob[j,h]>0;value+=math.log(float(prob[j,h]))
                            lq=value-logZ;assert abs(lq-float(a['logq'][i]))<1e-9
                            logweights.append(ll[i]-lq)
                        else:assert math.isnan(float(a['logq'][i]));logweights.append(ll[i])
                    maximum=max(logweights);un=[math.exp(x-maximum) for x in logweights];z=math.fsum(un);weights=[x/z for x in un]
                    assert max(abs(x-float(y)) for x,y in zip(logweights,a['logweights']))<1e-9
                    assert max(abs(x-float(y)) for x,y in zip(weights,a['weights']))<1e-10
                    ess=1/math.fsum(w*w for w in weights);assert abs(ess-rec['ess'])<1e-7 and abs(max(weights)-rec['max_weight'])<1e-10
                    u=float(np.random.default_rng([BASES[stage],DOMAIN,g,r,1]).random());assert u==rec['resampling_u']
                    cdf=[];total=0.
                    for w in weights:total+=w;cdf.append(total)
                    indices=[min(next((i for i,v in enumerate(cdf) if v>=(u+k)/16),M-1),M-1) for k in range(16)]
                    assert indices==list(map(int,a['indices']))
                    tuples=[tuple(map(int,row)) for row in a['worlds']]
                    assert rec['proposal_distinct_worlds']==len(set(tuples))
                    assert rec['selected_distinct_indices']==len(set(indices))
                    assert rec['selected_distinct_worlds']==len(set(tuples[i] for i in indices))
                    assert rec['sampler_sec']>0 and all(rec[k]>=0 for k in ('proposal_sec','likelihood_sec','resampling_sec'))
                    assert (rec['search_sec'] is None)==(stage=='calibration')
                    checked+=1;world_count+=M;rows.append(rec)
            save(TASK/'results/verification_progress.json',{'stage':stage,'sources_checked':g+1,'arm_decisions':checked,'proposal_worlds':world_count})
        by_stage[stage]=rows
    # Independently re-aggregate by independent source, never treat decisions as n.
    def audit(stage,M,saved):
        ratios=[];metrics={k:[] for k in saved['C_minus_B']}
        for g in range(N):
            rows=[r for r in by_stage[stage] if r['g']==g];B={r['round_index']:r for r in rows if r['actual_method']=='B'};C={r['round_index']:r for r in rows if r['actual_method']=='C' and r['effective_M']==M};assert B and set(B)==set(C)
            ratios.append(math.fsum(v['sampler_sec'] for v in C.values())/math.fsum(v['sampler_sec'] for v in B.values()))
            def val(r,key):
                if key=='ess_fraction':return r['ess']/r['effective_M']
                if key=='total_sec':return r['sampler_sec']+(r['search_sec'] or 0)
                return r[key]
            for key in metrics:
                values=[val(C[r],key)-val(B[r],key) for r in B if val(C[r],key) is not None and val(B[r],key) is not None]
                metrics[key].append(math.fsum(values)/len(values) if values else None)
        compare_ci(ratios,saved['sampler_ratio'])
        for key,a in metrics.items():
            if any(x is None for x in a):assert saved['C_minus_B'][key] is None
            else:compare_ci(a,saved['C_minus_B'][key])
        return scalar_ci(ratios)
    cal=json.loads((TASK/'results/calibration.json').read_text())
    for M in GRID:audit('calibration',M,cal['grid'][str(M)])
    best=min(GRID,key=lambda M:(abs(cal['grid'][str(M)]['sampler_ratio']['mean']-1),M));assert best==cal['M_selected']
    passed=.9<=cal['grid'][str(best)]['sampler_ratio']['mean']<=1.1;assert passed==cal['calibration_pass']
    if passed:
        v=json.loads((TASK/'results/validation.json').read_text());mean,low,high=audit('validation',best,v['results']);gate=.9<=mean<=1.1 and low>=.8 and high<=1.2
        assert gate==v['equal_sampler_time_gate'] and v['primary']==v['results']['C_minus_B']['selected_distinct_worlds']
    else:assert 'validation' not in by_stage
    save(TASK/'results/verification.json',{'utc':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),'arm_decisions_checked':checked,'proposal_worlds_checked':world_count,'all_density_structure_SIR_cluster_CI_gate_checks_pass':True,'scope':'Independent DP/scalar arithmetic; shared frozen factor/likelihood primitives; original timings cannot be independently reproduced exactly; external audit pending.'})
    log(f'Separate density/scalar/cluster reader passed {checked} decisions / {world_count} proposals')
if __name__=='__main__':main()
