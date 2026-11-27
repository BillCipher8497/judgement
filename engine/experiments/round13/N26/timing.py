from lib26 import *
def gate(stage):
    ratios=[];deltas=[];caps=0;nd=0
    for g in range(COUNTS[stage]):
        folder=TASK/'results'/stage/f'{g:02d}';assert (folder/'complete.json').exists()
        rows=[json.loads(p.read_text()) for p in folder.glob('r*.json')];B={r['round_index']:r for r in rows if r['method']=='B'};C={r['round_index']:r for r in rows if r['method']=='C'};assert B and set(B)==set(C)
        ratios.append(sum(v['sampler_seconds'] for v in C.values())/sum(v['sampler_seconds'] for v in B.values()))
        deltas.append(float(np.mean([C[r]['unique_output_worlds']-B[r]['unique_output_worlds'] for r in B])))
        caps+=sum(r['pilot_cap_hit'] for r in rows);nd+=len(rows)
    interval=ci(ratios);passed=.9<=interval['mean']<=1.1 and interval['lower']>=.8 and interval['upper']<=1.2 and caps==0
    return {'n_source_games':len(ratios),'source_ratios':ratios,'sampler_ratio':interval,'C_minus_B_output_diversity':ci(deltas),'pilot_cap_hits':caps,'arm_decisions':nd,'timing_gate_pass':passed}
def main():
    assert json.loads((TASK/'results/preflight.json').read_text())['pass']
    spec=importlib.util.spec_from_file_location('n26_readonly_prefix',R/'N23/run.py');prefix=importlib.util.module_from_spec(spec);spec.loader.exec_module(prefix)
    frozen,belief=freeze();lik=L.BidLikelihood(L.M_TA,L.Rules(),eps=.02)
    for stage in ('calibration','validation'):
        for g in range(COUNTS[stage]):
            check();guard(frozen);folder=TASK/'results'/stage/f'{g:02d}';snaps=prefix.snapshots(BASES[stage],g,folder/'snapshots.json')
            for j,s in enumerate(snaps['snapshots']):
                info=L.load(s['info']);r=s['round_index'];methods=('B','C') if (g+j)%2==0 else ('C','B')
                for method in methods:
                    p=folder/f'r{r:02d}_{method}.json'
                    if p.exists():assert json.loads(p.read_text())['raw_sha256']==sha(p.with_suffix('.npz'));continue
                    meta,raw,_=controlled(info,method,belief,lik,[BASES[stage],DOMAIN,g,r]);np.savez_compressed(p.with_suffix('.npz'),**raw)
                    meta.update(stage=stage,g=g,round_index=r,hero=g%4,info=s['info'],legal=s['legal'],raw_sha256=sha(p.with_suffix('.npz')));save(p,meta)
            save(folder/'complete.json',{'n_snapshots':len(snaps['snapshots']),'missing_rounds':snaps['missing_round_indices']});log(f'{stage} {g+1}/{COUNTS[stage]} complete')
        result=gate(stage);save(TASK/'results'/f'{stage}_gate.json',result);log(f'{stage} timing gate={result["timing_gate_pass"]}, ratio={result["sampler_ratio"]}')
    guard(frozen);save(TASK/'results/timing_complete.json',{'utc':stamp(),'calibration':json.loads((TASK/'results/calibration_gate.json').read_text())['timing_gate_pass'],'validation':json.loads((TASK/'results/validation_gate.json').read_text())['timing_gate_pass'],'games_not_yet_authorized_by_checks':True})
if __name__=='__main__':main()
