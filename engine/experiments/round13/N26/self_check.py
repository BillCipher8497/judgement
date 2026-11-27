from lib26 import *
def main():
    spec=importlib.util.spec_from_file_location('old_deterministic_controls',R/'N23/self_check.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.main()
    import lib26 as C
    class Fake:
        def __init__(self,a):self.phase=a[-1]
        def random(self):return .25
    oldrng=C.np.random.default_rng;oldsetup=C.setup;oldclock=C.time.perf_counter
    clock=[0.]
    def tick():clock[0]+=.025;return clock[0]
    def dummy(info,method,belief,lik):
        def draw(rng):return np.tile(np.array([1+rng.phase,4,8],np.uint64),(16,1)),np.zeros(16),np.zeros(16)
        return [1,2,3],draw
    try:
        C.np.random.default_rng=lambda a:Fake(a);C.setup=dummy;C.time.perf_counter=tick
        meta,raw,_=C.controlled(None,'C',None,None,[0])
        assert len(raw['main_worlds'])==len(raw['pilot_worlds'])==16*meta['pilot_batches']
        assert not np.array_equal(raw['main_worlds'],raw['pilot_worlds'])
        assert len(raw['indices'])==16 and meta['fallbacks']==meta['resets']==0
    finally:C.np.random.default_rng=oldrng;C.setup=oldsetup;C.time.perf_counter=oldclock
    assert states([BASES['calibration'],DOMAIN,0,4,0])!=states([BASES['calibration'],DOMAIN,0,4,1])
    save(TASK/'results/self_check.json',{'deterministic_controls_pass':True,'fixture_uses_no_stochastic_draws':True,'scope':'mock pilot/main separation/count replay plus frozen exact product/target controls'})
    print('N26 pilot/main fixed-count independence controls pass',flush=True)
if __name__=='__main__':main()
