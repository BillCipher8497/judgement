from lib23 import *

class Capture:
    def __init__(self):self.base=TargetAwarePolicy();self.round_index=-1;self.snapshots={}
    def play(self,info,legal,rng):
        r=self.round_index
        if r in ROUNDS and r not in self.snapshots and info.hand.bit_count()<=3 and legal.bit_count()>1:
            self.snapshots[r]={'info':dump(info),'legal':int(legal),'round_index':r}
        return self.base.play(info,legal,rng)

def snapshots(base,g,path):
    if path.exists():return json.loads(path.read_text())
    from judgement.engine import make_rngs,play_round
    hero=g%4;cap=Capture();agents=[Agent(ModelBidder(M_TA),TargetAwarePolicy()) for _ in range(4)];agents[hero]=Agent(ModelBidder(M_TA),cap)
    deal,prs=make_rngs(base+g,4)
    for r in range(25):
        check();cap.round_index=r;play_round(Rules(),agents,round_index=r,deal_rng=deal,policy_rngs=prs,record_trace=False)
    data={'seed':base+g,'hero':hero,'snapshots':[cap.snapshots[r] for r in ROUNDS if r in cap.snapshots],'missing_round_indices':[r for r in ROUNDS if r not in cap.snapshots]}
    assert data['snapshots'],'Source game lacks every requested snapshot; scope failure'
    save(path,data);return data

def freeze(belief):
    paths=[p for p in TASK.glob('*.py')]+[TASK/'PROTOCOL.md',TASK/'PREFLIGHT_AMENDMENT.md',TASK/'results/preflight.json',TASK/'results/preflight_v2.json',TASK/'results/preflight_extra.json']
    paths+=list((ENGINE/'judgement').rglob('*.py'))+[ENGINE/'experiments/play/common.py',N4/'policy.py',N4/'product.py',N4/'public_belief.py']
    paths += [ROOT/rel for rel in belief.artifacts]
    paths += [N4.parent/'N1/belief.py',ENGINE/'experiments/phase1/results/model_ta_final.json']
    s={str(p):sha(p) for p in paths}
    p=TASK/'results/sources.json'
    if p.exists():assert json.loads(p.read_text())==s,'Source/model freeze changed'
    else:save(p,s)
    return s

def source(stage,g,plan,belief,lik,search):
    base=BASES[stage];folder=TASK/'results'/stage/f'{g:02d}';data=snapshots(base,g,folder/'snapshots.json')
    rows=[]
    for j,snapshot in enumerate(data['snapshots']):
        info=load(snapshot['info']);r=snapshot['round_index'];order=plan[(g+j)%len(plan):]+plan[:(g+j)%len(plan)]
        assert info.trump==-1 and info.seat==g%4 and info.hand.bit_count()<=3
        for method,M in order:
            check();arm=f'{method}{M}';path=folder/f'r{r:02d}_{arm}.json';rawpath=path.with_suffix('.npz')
            if path.exists():assert rawpath.exists();record=json.loads(path.read_text())
            else:
                record,raw,worlds=sample(info,method,M,belief,lik,base,g,r)
                if search:
                    t=time.perf_counter();scores=search._scores(info,snapshot['legal'],worlds);record['search_sec']=time.perf_counter()-t;record['search_action_values']={str(k):float(v) for k,v in scores.items()}
                record.update(stage=stage,g=g,hero=g%4,round_index=r,original_n=info.n_cards,utc=stamp(),snapshot_sha256=sha(folder/'snapshots.json'))
                np.savez_compressed(rawpath,**raw);record['raw_sha256']=sha(rawpath);save(path,record)
            rows.append(record)
    save(folder/'complete.json',{'g':g,'n_snapshots':len(data['snapshots']),'n_arm_decisions':len(rows),'missing_round_indices':data['missing_round_indices']})
    log(f'{stage} source {g+1}/{N} complete, snapshots={len(data["snapshots"])}')

def summarise(stage,Ms):
    allrows=[]
    for g in range(N):
        folder=TASK/'results'/stage/f'{g:02d}';assert (folder/'complete.json').exists()
        rows=[json.loads(p.read_text()) for p in folder.glob('r*.json')];allrows+=rows
    result={}
    for M in Ms:
        paired=[];metrics={k:[] for k in ('selected_distinct_worlds','ess_fraction','max_weight','sampler_sec','search_sec','total_sec','proposal_distinct_worlds')}
        for g in range(N):
            selected=[r for r in allrows if r['g']==g];B={r['round_index']:r for r in selected if r['actual_method']=='B'};C={r['round_index']:r for r in selected if r['actual_method']=='C' and r['effective_M']==M};assert set(B)==set(C)
            bm=np.mean([v['sampler_sec'] for v in B.values()]);cm=np.mean([v['sampler_sec'] for v in C.values()]);paired.append(float(cm/bm))
            for key in metrics:
                def value(r):
                    if key=='ess_fraction':return r['ess']/r['effective_M']
                    if key=='total_sec':return r['sampler_sec']+(r['search_sec'] or 0)
                    return r[key]
                vals=[value(C[r])-value(B[r]) for r in B if value(C[r]) is not None and value(B[r]) is not None]
                metrics[key].append(float(np.mean(vals)) if vals else None)
        result[str(M)]={'source_ratios':paired,'sampler_ratio':ci(paired),'C_minus_B':{k:ci(v) if all(x is not None for x in v) else None for k,v in metrics.items()}}
    return result

def main():
    assert json.loads((TASK/'results/preflight_v2.json').read_text())['pass']
    assert json.loads((TASK/'results/preflight_extra.json').read_text())['pass']
    belief=FrozenBelief();lik=BidLikelihood(M_TA,Rules(),eps=.02);frozen=freeze(belief)
    for g in range(N):source('calibration',g,[('B',256)]+[('C',M) for M in GRID],belief,lik,None)
    cal=summarise('calibration',GRID);best=min(GRID,key=lambda M:(abs(cal[str(M)]['sampler_ratio']['mean']-1),M));ratio=cal[str(best)]['sampler_ratio']['mean'];ok=.90<=ratio<=1.10
    calibration={'M_selected':best,'calibration_pass':ok,'grid':cal,'window':[.9,1.1],'selection':'nearest mean paired source-game ratio; lowerM tie'};save(TASK/'results/calibration.json',calibration)
    if ok:
        search=N4Policy(lik,'B',K=16,M=256,pimc_cards=3)
        for g in range(N):source('validation',g,[('B',256),('C',best)],belief,lik,search)
        val=summarise('validation',[best])[str(best)];ratio=val['sampler_ratio'];gate=.9<=ratio['mean']<=1.1 and ratio['lower']>=.8 and ratio['upper']<=1.2
        save(TASK/'results/validation.json',{'selected_M':best,'equal_sampler_time_gate':gate,'results':val,'primary':val['C_minus_B']['selected_distinct_worlds'],'scope':'Equal-time only if independent timing gate passes; otherwise unequal-time diagnostic. No game policy performance.'})
    else:log('Calibration FAILED: no validation snapshots or timing draws; failure retained')
    assert all(sha(Path(p))==v for p,v in frozen.items())
    save(TASK/'results/complete.json',{'utc':stamp(),'calibration_pass':ok,'validation_run':ok,'scope':'Matched NT snapshots, corrected same-target C vs B; no game-score intervention.'})
if __name__=='__main__':main()
