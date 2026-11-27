from lib26 import *
import math
from verify_timing import audit_record,close
from scipy.stats import t
def interval(a,s):
    n=len(a);terms=[]
    for h in range(4):
        c=a[h::4];m=math.fsum(c)/len(c);var=math.fsum((x-m)**2 for x in c)/(len(c)-1);terms.append((.25**2*var/len(c),len(c)))
    v=math.fsum(x for x,_ in terms);den=math.fsum(x*x/(n-1) for x,n in terms);df=v*v/den if den else None;half=float(t.isf(.025,df))*math.sqrt(v) if df else 0.;mean=math.fsum(a)/n
    for k,x in [('mean',mean),('lower',mean-half),('upper',mean+half)]:close(s[k],x)
    assert s['n']==n
def main():
    guard(json.loads((TASK/'results/sources.json').read_text()))
    if (TASK/'results/games_not_run.json').exists():
        assert not (TASK/'results/games/screen').exists();save(TASK/'results/games_verification.json',{'games_not_run_gate_verified':True,'scientific_effect':None});return
    from judgement.trace import replay
    from judgement.state import RoundState
    from judgement.cards import parse_card,parse_suit
    belief=L.FrozenBelief();lik=L.BidLikelihood(L.M_TA,L.Rules(),eps=.02);ng=nd=nw=replays=0
    for stage in ('resource','screen','confirmation'):
        pairs=[]
        for g in range(COUNTS[stage]):
            check();pair={}
            for method in ('B','C'):
                folder=TASK/'results/games'/stage/f'{g:03d}';d=json.loads((folder/f'{method}.json').read_text());assert d['hero']==g%4 and d['seed']==BASES[stage]+g
                assert replay(d['trace'])==d['trace'];assert d['totals']==d['trace']['totals'];assert d['ties_as_win']==int(d['totals'][g%4]==max(d['totals']))
                rows=[json.loads(p.read_text()) for p in sorted((folder/method).glob('d*.json'))];assert len(rows)==d['active_decisions']<=15
                for i,m in enumerate(rows):
                    p=folder/method/f'd{i:02d}.npz';assert sha(p)==m['raw_sha256'];assert m['address_prefix']==[BASES[stage],DOMAIN,g,99,i]
                    with np.load(p) as z:raw={k:z[k].copy() for k in z.files}
                    nw+=audit_record(m,raw,L.load(m['info']),belief,lik);nd+=1
                    if stage!='resource' and g<4:
                        info=L.load(m['info']);opps=[(info.seat+k)%4 for k in (1,2,3)];worlds=[{p:int(raw['main_worlds'][int(j),h]) for h,p in enumerate(opps)} for j in raw['indices']]
                        pol=L.N4Policy(lik,'B',K=16,M=256,pimc_cards=3);scores=pol._scores(info,m['legal'],worlds)
                        assert {str(k):float(v) for k,v in scores.items()}==m['scores'];assert max(sorted(scores),key=lambda c:scores[c])==m['chosen'];replays+=1
                close(sum(m['sampler_seconds'] for m in rows),d['sampler_seconds']);close(sum(m['search_seconds'] for m in rows),d['search_seconds']);pair[method]=d;ng+=1
            pairs.append(pair);save(TASK/'results/game_verification_progress.json',{'arm_games':ng,'decisions':nd,'proposal_worlds':nw})
        if stage!='resource':
            saved=json.loads((TASK/'results'/f'{stage}_summary.json').read_text())
            for key,s in saved['contrasts_C_minus_B'].items():
                def value(r):return r['totals'][r['hero']] if key=='score' else r[key]
                interval([value(p['C'])-value(p['B']) for p in pairs],s)
    save(TASK/'results/games_verification.json',{'utc':stamp(),'arm_games':ng,'raw_decisions':nd,'pilot_and_main_proposals':nw,'saved_N_search_action_replays':replays,'all_trace_score_ties_raw_CI_checks_pass':True,'scope':'Fixed-count replay, not re-timing; shared frozen likelihood/search primitives, pending external.'})
if __name__=='__main__':main()
