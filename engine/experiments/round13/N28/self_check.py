from lib28 import *
def main():
    import lib28 as C
    class RNG:
        def __init__(self,a):self.phase=a[-1]
        def random(self):return .25
    old_rng=np.random.default_rng;old_setup=B.setup;old_cpu=time.process_time;old_wall=time.perf_counter
    ticks=[0.,0.]
    def cpu():ticks[0]+=.025;return ticks[0]
    def wall():ticks[1]+=.250;return ticks[1]
    def setup(*args):return [1,2,3],lambda rng:(np.tile(np.array([1+rng.phase,4,8],np.uint64),(16,1)),np.zeros(16),np.zeros(16))
    try:
        np.random.default_rng=lambda a:RNG(a);B.setup=setup;time.process_time=cpu;time.perf_counter=wall
        meta,raw=controlled(None,'C',None,None,[0]);assert meta['clock']=='process_time';assert len(raw['pilot_worlds'])==len(raw['main_worlds'])==16*meta['pilot_batches'];assert not np.array_equal(raw['pilot_worlds'],raw['main_worlds']);assert meta['sampler_wall_seconds']>meta['sampler_cpu_seconds'];assert meta['sampler_seconds']==meta['sampler_cpu_seconds']
    finally:np.random.default_rng=old_rng;B.setup=old_setup;time.process_time=old_cpu;time.perf_counter=old_wall
    save(TASK/'results/self_check.json',{'mock_clock_unit_and_phase_controls_pass':True,'no_random_draws':True});print('CPU-unit and independent-main deterministic controls pass',flush=True)
if __name__=='__main__':main()
