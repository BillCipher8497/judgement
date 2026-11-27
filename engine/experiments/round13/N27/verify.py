"""Separate eligibility/RNG, private-reach/manual-Q, scalar/75digit reader."""
from lib27 import TASK,R,S,W,TAGS,BASES,DOMAIN,np,F,save,sha,stamp,check,log,module,I
import math,json
V=module('n27_frozen_manual_reader',R/'N22/verify.py')
def close(a,b,tol=1e-8):assert abs(a-b)<tol*(1+abs(b)),(a,b)
def independent_selection(data,chosen,pop):
    from reference import public,legal
    for ti,tag in enumerate(TAGS):
        g=S.B.game(tag);excluded=set(json.loads((S.ROUND12/'N11/results'/tag/'selection.json').read_text())['indices'])
        excluded.update(int(p.stem) for p in (S.ROUND12/'N6/results'/tag).glob('*.json') if p.stem.isdigit())
        groups={str(h):[] for h in range(4)}
        for kid,key in enumerate(data[tag]['keys']):
            if kid in excluded or int(data[tag]['reach_count'][kid])<2:continue
            actor,hand,hist=S.B.decode(key);played,_,turn=public(g,hist)
            if turn!=actor or set(hand)&set(played[actor]):continue
            trick=[(j,c) for j,c in enumerate(hist[4:])]
            if len(hist[4:])>=4:continue
            if len(legal(g,hand,trick))>=2:groups[str(actor)].append(kid)
        assert groups==pop[tag]['eligible_by_actor'] and sorted(excluded)==pop[tag]['excluded'];used=set()
        for stage,base in BASES.items():
            expected=[]
            for actor in range(4):
                ids=[i for i in groups[str(actor)] if i not in used];address=[base,DOMAIN,ti,actor];draw=list(map(int,np.random.default_rng(address).choice(ids,16,replace=False)));saved=chosen[stage][tag]['by_actor'][str(actor)];assert saved=={'indices':draw,'address':address};used.update(draw);expected+=draw
            assert chosen[stage][tag]['indices']==expected
def entropy_check(t,f,c):
    owners,post,Q=t['owners'],t['posterior'],t['Q'];theta=list(map(F,f['theta']));energy=[sum((theta[3*j+int(k)] for j,k in enumerate(w)),F(0)) for w in owners];shift=max(energy)
    # Independent floating forwards and fixed decoder (not optimizer status).
    e=[math.fsum(float(theta[3*j+int(k)]) for j,k in enumerate(w)) for w in owners];mx=max(e);den=math.fsum(math.exp(x-mx) for x in e);p=[math.exp(x-mx)/den for x in e]
    for a,b in zip(p,f['probabilities']):close(a,b)
    values=[math.fsum(prob*int(v) for prob,v in zip(p,Q[:,a])) for a in range(Q.shape[1])];choice=next(i for i,x in enumerate(values) if x>=max(values)-1e-10);assert choice==f['choice_index']==c['selected_action']
    for a,b in zip(values,f['predicted_values']):close(a,b)
    target=sum((energy[int(i)] for i in post),F(0))/len(post);kl=mx+math.log(den)-float(target)-math.log(len(post));close(kl,f['KL_numeric'])
    errors=[abs(math.fsum(v for v,w in zip(p,owners) if w[j]==k)-sum(int(owners[int(i),j])==k for i in post)/len(post)) for j in range(owners.shape[1]) for k in range(3)];close(max(errors),f['moment_residual_numeric'])
    truth=[F(sum(int(v) for v in Q[post,a]),len(post)) for a in range(Q.shape[1])];assert list(map(str,truth))==c['true_values_exact'];best=max(truth);relevant=min(truth)<best;assert relevant==c['decision_relevant'];assert best-truth[choice]==F(c['numeric_true_regret_exact'])
    if not relevant:assert c['classification']=='indifferent';return
    q=list(map(F,c['q_exact']));assert len(q)==len(owners) and min(q)>=0 and sum(q)==1
    for j in range(owners.shape[1]):
        for k in range(3):assert sum((v for v,w in zip(q,owners) if w[j]==k),F(0))==F(sum(int(owners[int(i),j])==k for i in post),len(post))
    terms=[I.enc(x-shift,'exp') for x in energy];zl=sum(x[0] for x in terms);zu=sum(x[1] for x in terms);hl=hu=F(0)
    for prob in q:
        if prob:
            lo,hi=I.enc(prob,'ln');hl-=prob*hi;hu-=prob*lo
    gl=shift+I.enc(zl,'ln')[0]-target-hu;gu=shift+I.enc(zu,'ln')[1]-target-hl;assert gl<=F(c['entropy_gap_lower_exact'])<=F(c['entropy_gap_upper_exact'])<=gu and gu>=0
    correct=truth[choice]==best;others=[i for i,x in enumerate(truth) if (x<best if correct else x==best)];assert len(others)==len(c['comparisons']);allpass=True
    for other,saved in zip(others,c['comparisons']):
        d=[int(row[choice])-int(row[other]) for row in Q];nl=sum((v*x[0 if v>=0 else 1] for v,x in zip(d,terms)),F(0));nu=sum((v*x[1 if v>=0 else 0] for v,x in zip(d,terms)),F(0));ratios=[x/z for x in (nl,nu) for z in (zl,zu)];lo=min(ratios);hi=max(ratios);width=max(d)-min(d)
        assert saved['other_action']==other and F(saved['range_exact'])==width;assert lo<=F(saved['lower_exact'])<=F(saved['upper_exact'])<=hi
        passed=lo>0 and 2*lo*lo>width*width*gu;assert passed==saved['certified'];allpass &= passed
    label=('certified safe' if correct else 'certified inferior ideal preference') if allpass else 'uncertified';assert label==c['classification']
    if allpass:assert F(c['ideal_regret_lower_bound_exact'])==(F(0) if correct else min(best-v for v in truth if v<best))
def main():
    out=TASK/'results';frozen=json.loads((out/'sources.json').read_text());S.full_input_check(frozen);selection=json.loads((out/'selection.json').read_text());pop=json.loads((out/'population.json').read_text());binding=json.loads((out/'selection_freeze.json').read_text());assert sha(out/'selection.json')==binding['selection_sha256'] and sha(out/'population.json')==binding['population_sha256'];data={tag:W.corpus(tag) for tag in TAGS};independent_selection(data,selection,pop)
    failed=(out/'scope_failure.json').exists();n=entries=fits=0;summaries={}
    for stage in BASES:
        summaries[stage]={}
        for tag in TAGS:
            g=S.B.game(tag);ids=([v['indices'][0] for v in selection[stage][tag]['by_actor'].values()] if failed else selection[stage][tag]['indices']);counts={k:0 for k in ('contexts','relevant','indifferent','certified_safe','certified_bad','uncertified','numeric_wrong','solver_failures','moment_flags','ambiguity_flags')}
            assert {int(p.stem) for p in (out/stage/tag).glob('*.npz')}==set(ids)
            for kid in ids:
                check();p=out/stage/tag/f'{kid:07d}.npz';t=S.B.load(p);assert sha(p)==json.loads(p.with_suffix('.json').read_text())['table_sha256'];hero,hand,hist=S.B.decode(data[tag]['keys'][kid]);assert hero==int(t['hero']) and hand==tuple(map(int,t['hand'])) and hist==tuple(map(int,t['history']))
                full,reached=V.direct_posterior(g,hero,hand,hist,V.myopic_bid,V.ta_card);worlds=[tuple(tuple(map(int,h)) for h in w) for w in t['hands']];assert set(full)==set(worlds) and len(worlds)==len(set(worlds))==len(full);assert [i for i,w in enumerate(worlds) if w in reached]==t['posterior'].tolist()
                assert list(map(int,t['actions']))==V.legal(g,hand,list(enumerate(hist[4:])))
                assert len({tuple(map(int,row)) for row in t['owners']})==len(worlds)
                unseen=sorted(set(g.deck)-set(hand)-set(hist[4:]));assert unseen==t['unseen'].tolist();opps=[(hero+j)%4 for j in (1,2,3)]
                for i,w in enumerate(worlds):
                    assert [next(h for h,p in enumerate(opps) if c in w[p]) for c in unseen]==t['owners'][i].tolist()
                    for a,action in enumerate(t['actions']):assert V.manual(g,w,hero,hist,int(action))==int(t['Q'][i,a]);entries+=1
                V.clear_mid();n+=1
                if not failed:
                    f=json.loads(p.with_name(f'{kid:07d}_fit.json').read_text());c=json.loads(p.with_name(f'{kid:07d}_certificate.json').read_text());entropy_check(t,f,c);fits+=1
                    counts['contexts']+=1;counts['relevant']+=c['decision_relevant'];counts['indifferent']+=not c['decision_relevant'];counts['certified_safe']+=c['classification']=='certified safe';counts['certified_bad']+=c['classification']=='certified inferior ideal preference';counts['uncertified']+=c['classification']=='uncertified';counts['numeric_wrong']+=F(c['numeric_true_regret_exact'])>0;counts['solver_failures']+=not f['optimizer_success'];counts['moment_flags']+=f['moment_residual_numeric']>1e-8;counts['ambiguity_flags']+=f['ambiguous'] and c['decision_relevant']
                save(out/'verification_progress.json',{'utc':stamp(),'contexts':n,'integer_values':entries,'fits_and_certificates':fits,'target':16 if failed else 256})
            if not failed:assert counts==json.loads((out/stage/tag/'summary.json').read_text());summaries[stage][tag]=counts
    assert n==(16 if failed else 256);S.full_input_check(frozen);save(out/'verification.json',{'utc':stamp(),'n_contexts':n,'n_integer_world_action_values':entries,'n_fits_and_certificates':fits,'resource_scope_failure':failed,'all_selection_support_manual_forward_entropy_checks_pass':True,'summaries':summaries,'scope':'Separate Codex paths; shared private TA and Decimal primitive, no external verdict or population inference.'});log(f'N27 separate check complete: {n} contexts / {entries} payoffs / {fits} fits')
if __name__=='__main__':main()
