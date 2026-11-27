from lib26 import *
from policy26 import BudgetPolicy
def strat_ci(a):
    from scipy.stats import t
    a=np.asarray(a,float);cells=[a[np.arange(len(a))%4==h] for h in range(4)];assert all(len(x)>=2 for x in cells)
    terms=[float(x.var(ddof=1))*.25**2/len(x) for x in cells];v=sum(terms);den=sum(x*x/(len(c)-1) for x,c in zip(terms,cells));df=v*v/den if den else None;half=float(t.ppf(.975,df))*v**.5 if df else 0.;m=float(a.mean())
    return {'mean':m,'lower':m-half,'upper':m+half,'n':len(a),'n_per_seat':[len(x) for x in cells],'df':df,'CI':'paired four-seat stratified Welch-Satterthwaite t95%'}
def pair(stage,g,belief,lik):
    base=BASES[stage];folder=TASK/'results/games'/stage/f'{g:03d}';start=time.perf_counter()
    for method in (('B','C') if g%2==0 else ('C','B')):
        p=folder/f'{method}.json'
        if p.exists():continue
        check();pol=BudgetPolicy(lik,belief,method,base,g,folder/method);agents=[L.Agent(L.ModelBidder(L.M_TA),L.TargetAwarePolicy()) for _ in range(4)];agents[g%4]=L.Agent(L.ModelBidder(L.M_TA),pol)
        tick=time.perf_counter();result=L.play_game(L.Rules(),agents,base+g,record_trace=True);wall=time.perf_counter()-tick
        rows=[json.loads(x.read_text()) for x in (folder/method).glob('d*.json')]
        save(p,{'stage':stage,'g':g,'seed':base+g,'hero':g%4,'method':method,'totals':list(map(float,result.totals)),'ties_as_win':int(result.totals[g%4]==max(result.totals)),'trace':result.trace,'active_decisions':pol.active,'sampler_seconds':sum(r['sampler_seconds'] for r in rows),'search_seconds':sum(r['search_seconds'] for r in rows),'wall_seconds':wall,'pilot_cap_hits':sum(r['pilot_cap_hit'] for r in rows)})
    elapsed=time.perf_counter()-start;save(folder/'complete.json',{'pair_wall_seconds':elapsed,'g':g});return elapsed
def summary(stage):
    pairs=[{m:json.loads((TASK/'results/games'/stage/f'{g:03d}'/f'{m}.json').read_text()) for m in ('B','C')} for g in range(COUNTS[stage])]
    metrics={}
    for key in ('score','ties_as_win','sampler_seconds','search_seconds','wall_seconds','active_decisions'):
        def val(r):return r['totals'][r['hero']] if key=='score' else r[key]
        metrics[key]=strat_ci([val(p['C'])-val(p['B']) for p in pairs])
    return {'n_pairs':len(pairs),'contrasts_C_minus_B':metrics,'scope':'NT-only adaptive sampler/controller intervention; timing matched on independent baseline snapshots, not automatically total game costs.'}
def main():
    verified=json.loads((TASK/'results/timing_verification.json').read_text());frozen=json.loads((TASK/'results/sources.json').read_text());guard(frozen)
    if not verified['games_gate_pass']:
        save(TASK/'results/games_not_run.json',{'reason':'predeclared timing/implementation gate failed','n_policy_games':0,'scientific_effect':None});log('N26 gated policy games NOT RUN');return
    belief=L.FrozenBelief();lik=L.BidLikelihood(L.M_TA,L.Rules(),eps=.02)
    costs=[pair('resource',g,belief,lik) for g in range(2)];forecast=2*max(costs)*128+300;ok=forecast<=5400;save(TASK/'results/resource_gate.json',{'resource_pairs':2,'forecast_seconds':forecast,'limit_seconds':5400,'pass':ok,'outcomes_excluded':True})
    if not ok:
        save(TASK/'results/games_not_run.json',{'reason':'resource gate failed','n_resource_pairs':2,'n_scientific_pairs':0,'scientific_effect':None});return
    for stage in ('screen','confirmation'):
        for g in range(COUNTS[stage]):
            guard(frozen);pair(stage,g,belief,lik)
            if (g+1)%4==0:log(f'{stage} {g+1}/{COUNTS[stage]} complete')
        save(TASK/'results'/f'{stage}_summary.json',summary(stage))
    guard(frozen);save(TASK/'results/games_complete.json',{'utc':stamp(),'n_screen_pairs':64,'n_confirmation_pairs':64});log('N26 fixed-count paired games complete')
if __name__=='__main__':main()
