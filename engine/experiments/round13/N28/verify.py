"""Output-only adapter of frozen independent raw/firstness reader, plus wall CIs."""
from lib28 import *
import math
def main():
    spec=importlib.util.spec_from_file_location('n28_frozen_raw_reader',R/'N26/verify_timing.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v);v.TASK=TASK;v.BASES=BASES;v.COUNTS=COUNTS
    def redirected(path,d):
        path=Path(path);assert TASK in path.parents
        if path.name=='timing_verification.json':
            d['cpu_gates_pass']=d.pop('games_gate_pass');d['policy_games_authorized']=False;d['scope']='CPU, NOT wallclock; frozen independent raw/firstness reader, shared primitives; no games authorized; pending external.'
        save(path,d)
    v.save=redirected;v.log=lambda s:log(s.replace('N26','N28 CPU reader'));v.main()
    decisions=0
    for stage in BASES:
        ratios=[]
        for g in range(COUNTS[stage]):
            rows=[json.loads(p.read_text()) for p in (TASK/'results'/stage/f'{g:02d}').glob('r*.json')];b={x['round_index']:x for x in rows if x['method']=='B'};c={x['round_index']:x for x in rows if x['method']=='C'}
            for r in rows:
                assert r['clock']=='process_time' and r['sampler_seconds']==r['sampler_cpu_seconds'];assert r['address_prefix']==[BASES[stage],DOMAIN,g,r['round_index']];assert r['sampler_wall_seconds']>0;decisions+=1
            ratios.append(math.fsum(x['sampler_wall_seconds'] for x in c.values())/math.fsum(x['sampler_wall_seconds'] for x in b.values()))
        d=json.loads((TASK/'results'/f'{stage}_gate.json').read_text());v.independent_ci(ratios,d['wall_sampler_ratio']);assert d['policy_games_authorized'] is False
    save(TASK/'results/wall_verification.json',{'n_decisions':decisions,'wall_cluster_CIs_and_clock_units_pass':True,'policy_games_authorized':False});log('CPU raw and separate wall-time audit complete; NO policy games')
if __name__=='__main__':main()
