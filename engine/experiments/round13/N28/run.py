from lib28 import *
def gate(stage):
    cpu=[];wall=[];diversity=[];caps=0
    for g in range(COUNTS[stage]):
        folder=TASK/'results'/stage/f'{g:02d}';assert (folder/'complete.json').exists();rows=[json.loads(p.read_text()) for p in folder.glob('r*.json')];b={x['round_index']:x for x in rows if x['method']=='B'};c={x['round_index']:x for x in rows if x['method']=='C'};assert b and set(b)==set(c)
        for metric,arr in [('sampler_seconds',cpu),('sampler_wall_seconds',wall)]:arr.append(sum(x[metric] for x in c.values())/sum(x[metric] for x in b.values()))
        diversity.append(float(np.mean([c[r]['unique_output_worlds']-b[r]['unique_output_worlds'] for r in b])));caps+=sum(x['pilot_cap_hit'] for x in rows)
    interval=ci(cpu);passed=.9<=interval['mean']<=1.1 and interval['lower']>=.8 and interval['upper']<=1.2 and caps==0
    return {'clock':'process_time','sampler_ratio':interval,'wall_sampler_ratio':ci(wall),'C_minus_B_output_diversity':ci(diversity),'pilot_cap_hits':caps,'timing_gate_pass':passed,'cpu_gate_pass':passed,'policy_games_authorized':False}
def main():
    assert json.loads((TASK/'results/preflight.json').read_text())['pass'];belief=L.FrozenBelief();frozen=freeze(belief);lik=L.BidLikelihood(L.M_TA,L.Rules(),eps=.02)
    spec=importlib.util.spec_from_file_location('n28_readonly_prefix',R/'N23/run.py');prefix=importlib.util.module_from_spec(spec);spec.loader.exec_module(prefix)
    for stage in BASES:
        for g in range(COUNTS[stage]):
            check();B.guard(frozen);folder=TASK/'results'/stage/f'{g:02d}';snaps=prefix.snapshots(BASES[stage],g,folder/'snapshots.json')
            for j,s in enumerate(snaps['snapshots']):
                for method in (('B','C') if (g+j)%2==0 else ('C','B')):
                    p=folder/f"r{s['round_index']:02d}_{method}.json"
                    if p.exists():assert json.loads(p.read_text())['raw_sha256']==sha(p.with_suffix('.npz'));continue
                    meta,raw=controlled(L.load(s['info']),method,belief,lik,[BASES[stage],DOMAIN,g,s['round_index']]);np.savez_compressed(p.with_suffix('.npz'),**raw);meta.update(stage=stage,g=g,round_index=s['round_index'],hero=g%4,info=s['info'],legal=s['legal'],raw_sha256=sha(p.with_suffix('.npz')));save(p,meta)
            save(folder/'complete.json',{'n_snapshots':len(snaps['snapshots']),'missing':snaps['missing_round_indices']});log(f'{stage} source{g+1}/{COUNTS[stage]} complete')
        d=gate(stage);save(TASK/'results'/f'{stage}_gate.json',d);log(f'{stage} CPU gate {d["cpu_gate_pass"]}: {d["sampler_ratio"]}')
    B.guard(frozen);save(TASK/'results/complete.json',{'utc':stamp(),'cpu_not_wall':True,'policy_games_run':0})
if __name__=='__main__':main()
