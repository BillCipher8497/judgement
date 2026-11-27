from pathlib import Path
import sys,json,time,importlib.util
TASK=Path(__file__).resolve().parent;R=TASK.parent
sys.path.insert(0,str(R/'N26'));import lib26 as B
L=B.L;np=B.np;ROOT=B.ROOT;ENGINE=B.ENGINE
BASES={'calibration':2530000000,'validation':2540000000};COUNTS={'calibration':8,'validation':16};DOMAIN=0x4e58
save=B.save;sha=B.sha;stamp=B.stamp;check=B.check;ci=B.ci
def log(s):
    with (TASK/'STATUS.txt').open('a',encoding='utf-8') as f:f.write(stamp()+' '+s+'\n')
    print(s,flush=True)
def addresses():
    for stage,b in BASES.items():
        for g in range(COUNTS[stage]):
            yield [b+g]
            for r in L.ROUNDS:
                for p in range(3):yield [b,DOMAIN,g,r,p]
def controlled(info,method,belief,lik,address):
    check();wall=time.perf_counter();cpu=time.process_time();rng=np.random.default_rng(address+[0]);opps,draw=B.setup(info,method,belief,lik);pilot=[];ticks=[]
    for i in range(2048):
        check();pilot.append(draw(rng));ticks.append(time.process_time()-cpu)
        if ticks[-1]>=.100:break
    pilot_cpu=time.process_time()-cpu;pilot_wall=time.perf_counter()-wall;nb=len(pilot)
    main_cpu_start=time.process_time();main_wall_start=time.perf_counter();rng=np.random.default_rng(address+[1]);opps,draw=B.setup(info,method,belief,lik);main=[draw(rng) for _ in range(nb)];main_cpu=time.process_time()-main_cpu_start;main_wall=time.perf_counter()-main_wall_start
    raw={}
    for phase,blocks in (('pilot',pilot),('main',main)):
        for k,j in (('worlds',0),('logL',1),('logq',2)):raw[f'{phase}_{k}']=np.concatenate([v[j] for v in blocks])
    ll=raw['main_logL'];lw=ll if method=='B' else ll-raw['main_logq'];w=np.exp(lw-lw.max());w/=w.sum();u=float(np.random.default_rng(address+[2]).random());idx=np.minimum(np.searchsorted(np.cumsum(w),(u+np.arange(16))/16),len(w)-1);raw.update(logweights=lw,weights=w,indices=idx,pilot_batch_elapsed=np.array(ticks))
    total_cpu=time.process_time()-cpu;total_wall=time.perf_counter()-wall;worlds=raw['main_worlds'];uniq=lambda a:len({tuple(map(int,x)) for x in a})
    meta={'method':method,'actual_method':method,'target':'bidL on structuralF','clock':'process_time','address_prefix':address,'pilot_batches':nb,'effective_M':16*nb,'pilot_seconds':pilot_cpu,'main_seconds':main_cpu,'sampler_seconds':total_cpu,'sampler_cpu_seconds':total_cpu,'sampler_wall_seconds':total_wall,'pilot_wall_seconds':pilot_wall,'main_wall_seconds':main_wall,'pilot_cap_hit':nb==2048 and ticks[-1]<.100,'resets':0,'fallbacks':0,'ess':float(1/np.sum(w*w)),'max_weight':float(w.max()),'unique_proposals':uniq(worlds),'unique_output_worlds':uniq(worlds[idx]),'unique_output_indices':len(set(map(int,idx))),'resampling_u':u,'K':16}
    return meta,raw
def freeze(belief):
    old=json.loads((R/'N26/results/sources.json').read_text());B.guard(old)
    sources={str(p):sha(p) for p in list(TASK.glob('*.py'))+[TASK/'PROTOCOL.md',TASK/'results/preflight.json']};sources.update(old)
    # Current N26 reporter is irrelevant; use only the immutable recorded dependencies.
    path=TASK/'results/sources.json'
    if path.exists():assert json.loads(path.read_text())==sources
    else:save(path,sources)
    return sources
