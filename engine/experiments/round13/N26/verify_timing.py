"""No controller calls: independent density/scalar/time-rule/trace audit."""
from lib26 import *
import math
from scipy.stats import t
spec=importlib.util.spec_from_file_location('n26_old_independent_density',R/'N23/verify.py');V=importlib.util.module_from_spec(spec);spec.loader.exec_module(V)
def close(a,b,tol=1e-8):assert abs(a-b)<=tol*(1+abs(b)),(a,b)
def audit_record(meta,raw,info,belief,lik):
    method=meta['method'];assert method==meta['actual_method'] and meta['resets']==meta['fallbacks']==0
    opps=[(info.seat+k)%4 for k in (1,2,3)];M=meta['effective_M'];nb=meta['pilot_batches'];assert M==nb*16 and 1<=nb<=2048
    elapsed=raw['pilot_batch_elapsed'];assert len(elapsed)==nb and all(v<.1 for v in elapsed[:-1])
    assert bool(meta['pilot_cap_hit'])==(nb==2048 and elapsed[-1]<.1)
    assert elapsed[-1]>=.1 or meta['pilot_cap_hit'];assert np.all(np.diff(elapsed)>=0)
    prefix=meta['address_prefix'];assert len(set(tuple(prefix+[i]) for i in range(3)))==3
    cards,prob,_,_=belief.factors(info);caps=[info.cards_left(p) for p in opps]+[52-4*info.n_cards];logZ=V.partition(prob,caps)
    unknown=sum(1<<int(c) for c in cards);bi=L.BidInformedWorlds(lik)
    from judgement.cards import SUIT_MASK
    total=0
    for phase in ('pilot','main'):
        masks=raw[f'{phase}_worlds'];assert len(masks)==M;worlds=[]
        for row in masks:
            seen=0;w={}
            for p,h in zip(opps,row):
                h=int(h);assert not h&~unknown and not h&seen and h.bit_count()==info.cards_left(p)
                for suit in range(4):
                    if info.voids[p]>>suit&1:assert not h&SUIT_MASK[suit]
                seen|=h;w[p]=h
            worlds.append(w)
        ll=[]
        for i in range(0,M,61):ll.extend(map(float,bi.log_weights(info,worlds[i:i+61])))
        assert max(abs(a-float(b)) for a,b in zip(ll,raw[f'{phase}_logL']))<1e-8
        for i,w in enumerate(worlds):
            if method=='C':
                energy=math.fsum(math.log(float(prob[j,next((h for h,p in enumerate(opps) if w[p]>>int(c)&1),3)])) for j,c in enumerate(cards));close(energy-logZ,float(raw[f'{phase}_logq'][i]))
            else:assert math.isnan(float(raw[f'{phase}_logq'][i]))
        total+=M
    # Independent re-draw of MAIN only using fixed archived N, never re-time pilot.
    rng=np.random.default_rng(prefix+[1])
    if method=='B':
        hs=L.HandSampler(info);worlds=[hs.sample(rng) for _ in range(M)];expected=np.array([[w[p] for p in opps] for w in worlds],np.uint64)
    else:
        cp=L.ConstraintProduct(cards,prob,caps,opps);parts=[]
        for _ in range(nb):
            worlds,_,_=cp.draw(16,rng);parts.extend([[w[p] for p in opps] for w in worlds])
        expected=np.array(parts,np.uint64)
    np.testing.assert_array_equal(expected,raw['main_worlds'])
    logweights=[float(l) if method=='B' else float(l-q) for l,q in zip(raw['main_logL'],raw['main_logq'])]
    mx=max(logweights);un=[math.exp(v-mx) for v in logweights];z=math.fsum(un);w=[v/z for v in un]
    for a,b in zip(logweights,raw['logweights']):close(a,float(b))
    for a,b in zip(w,raw['weights']):close(a,float(b))
    close(1/math.fsum(v*v for v in w),meta['ess']);close(max(w),meta['max_weight'])
    u=float(np.random.default_rng(prefix+[2]).random());assert u==meta['resampling_u'];cdf=[];acc=0
    for v in w:acc+=v;cdf.append(acc)
    idx=[next((i for i,v in enumerate(cdf) if v>=(u+k)/16),M-1) for k in range(16)];assert idx==list(map(int,raw['indices']))
    tuples=[tuple(map(int,r)) for r in raw['main_worlds']];assert len(set(tuples))==meta['unique_proposals'];assert len(set(idx))==meta['unique_output_indices'];assert len(set(tuples[i] for i in idx))==meta['unique_output_worlds']
    assert meta['sampler_seconds']>=meta['pilot_seconds']+meta['main_seconds']>0
    return total
def independent_ci(a,s):
    n=len(a);m=math.fsum(a)/n;se=math.sqrt(math.fsum((x-m)**2 for x in a)/(n-1)/n);half=float(t.isf(.025,n-1))*se
    assert s['n']==n
    for k,v in [('mean',m),('lower',m-half),('upper',m+half)]:close(s[k],v)
def main():
    frozen=json.loads((TASK/'results/sources.json').read_text());guard(frozen);belief=L.FrozenBelief();lik=L.BidLikelihood(L.M_TA,L.Rules(),eps=.02);checked=worlds=observations=games=0;gates=[]
    from judgement.state import RoundState
    from judgement.cards import parse_card,parse_suit
    for stage in ('calibration','validation'):
        ratios=[];deltas=[];cap=0
        for g in range(COUNTS[stage]):
            check();folder=TASK/'results'/stage/f'{g:02d}';snaps=json.loads((folder/'snapshots.json').read_text());expected={s['round_index']:s for s in snaps['snapshots']};records={}
            for p in folder.glob('r*.json'):
                m=json.loads(p.read_text());assert m['raw_sha256']==sha(p.with_suffix('.npz'))
                with np.load(p.with_suffix('.npz')) as data:raw={k:data[k].copy() for k in data.files}
                worlds+=audit_record(m,raw,L.load(m['info']),belief,lik);checked+=1;records[(m['round_index'],m['method'])]=m;cap+=m['pilot_cap_hit']
            B={r:records[r,'B'] for r in expected};C={r:records[r,'C'] for r in expected};ratios.append(math.fsum(v['sampler_seconds'] for v in C.values())/math.fsum(v['sampler_seconds'] for v in B.values()));deltas.append(math.fsum(C[r]['unique_output_worlds']-B[r]['unique_output_worlds'] for r in B)/len(B))
            agents=[L.Agent(L.ModelBidder(L.M_TA),L.TargetAwarePolicy()) for _ in range(4)];trace=L.play_game(L.Rules(),agents,BASES[stage]+g,record_trace=True).trace;found=set()
            for rt in trace['rounds']:
                r=rt['round']
                if r not in L.ROUNDS:continue
                hands=[sum(1<<parse_card(c) for c in h) for h in rt['hands']];st=RoundState(L.Rules(),rt['n_cards'],parse_suit(rt['trump']),rt['dealer'],hands)
                for p,b in rt['bids']:assert st.to_act==p;st.apply_bid(b)
                for p,c in rt['plays']:
                    legal=st.legal_cards()
                    if r not in found and p==g%4 and st.hands[p].bit_count()<=3 and legal.bit_count()>1:
                        found.add(r);assert r in expected;obs=st.info_state(p).snapshot();old=L.load(expected[r]['info'])
                        for key in expected[r]['info']:assert getattr(obs,key)==getattr(old,key)
                        assert legal==expected[r]['legal'];observations+=1
                    assert st.to_act==p;st.apply_card(parse_card(c))
            assert found==set(expected);games+=1;save(TASK/'results/verification_progress.json',{'arm_decisions':checked,'worlds':worlds,'source_games':games})
        result=json.loads((TASK/'results'/f'{stage}_gate.json').read_text());independent_ci(ratios,result['sampler_ratio']);independent_ci(deltas,result['C_minus_B_output_diversity']);s=result['sampler_ratio'];passed=.9<=s['mean']<=1.1 and s['lower']>=.8 and s['upper']<=1.2 and cap==0;assert passed==result['timing_gate_pass'];gates.append(passed)
    guard(frozen);save(TASK/'results/timing_verification.json',{'utc':stamp(),'n_arm_decisions':checked,'n_pilot_and_main_worlds':worlds,'n_source_games':games,'n_snapshots':observations,'separate_checks_pass':True,'games_gate_pass':all(gates),'scope':'Independent density/scalar/firstness paths; shared frozen proposal/likelihood primitives and saved-N main replay; pending external.'});log(f'N26 timing check complete; games gate={all(gates)}')
if __name__=='__main__':main()
