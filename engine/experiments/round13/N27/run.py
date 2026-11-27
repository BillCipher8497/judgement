from lib27 import *
def main():
    out=TASK/'results';out.mkdir(exist_ok=True)
    receipt=json.loads((R/'N26/results/preflight.json').read_text());assert receipt['pass'] and receipt['N27_bases']==list(BASES.values())
    # New task sources plus every reused scientific implementation and old input.
    sources=list(TASK.glob('*.py'))+[TASK/'PROTOCOL.md',R/'N22/study22.py',R/'N22/verify.py',R/'N25/run.py',R/'N25/verify.py',R/'N25/intervals.py',R/'N20/study.py',R/'N20/exact_lp.py',S.ROUND12/'N2/reference.py',S.ROUND12/'N9/n9lib.py',S.B.ENGINE/'experiments/round9/D3/bounded_ta.py',S.B.ENGINE/'judgement/cfr/toy.py',S.B.ENGINE/'judgement/cfr/heuristics.py']
    inputs=[R/'N26/results/preflight.json',R/'N26/results/seed_addresses.jsonl']
    for tag in TAGS:inputs += [S.ROUND12/'N2/results'/tag/'posterior_supports.npz',S.ROUND12/'N2/results'/tag/'posterior_manifest.json',S.ROUND12/'N11/results'/tag/'selection.json']
    for tag in TAGS:inputs += [p for p in (S.ROUND12/'N6/results'/tag).glob('*.json') if p.stem.isdigit()]
    frozen=S.freeze(out,sources,inputs);assert np.__version__=='2.5.4'
    data={tag:W.corpus(tag) for tag in TAGS}
    if (out/'selection.json').exists():chosen=json.loads((out/'selection.json').read_text())
    else:
        chosen,population=selection(data);save(out/'population.json',population);save(out/'selection.json',chosen)
        save(out/'selection_freeze.json',{'utc':stamp(),'selection_sha256':sha(out/'selection.json'),'population_sha256':sha(out/'population.json'),'scope':'All256IDs frozen before any new payoffs; reserved fresh roots only used for selection.'})
    selected_freeze=json.loads((out/'selection_freeze.json').read_text())
    assert sha(out/'selection.json')==selected_freeze['selection_sha256'] and sha(out/'population.json')==selected_freeze['population_sha256']
    order=[];pilot=[];structures={}
    for stage in BASES:
        for tag in TAGS:
            for actor,row in chosen[stage][tag]['by_actor'].items():
                pilot.append((stage,tag,row['indices'][0]))
            for kid in chosen[stage][tag]['indices']:
                key=(stage,tag,kid);order.append(key);structures[key]=W.structure(tag,kid,data[tag])
    order=pilot+[key for key in order if key not in pilot];work=sum(len(s['worlds'])*len(s['actions']) for s in structures.values());rates=[]
    for pos,(stage,tag,kid) in enumerate(order):
        assert sha(out/'selection.json')==selected_freeze['selection_sha256']
        S.guard(frozen);s=structures[stage,tag,kid];folder=out/stage/tag;folder.mkdir(parents=True,exist_ok=True);p=folder/f'{kid:07d}.npz';meta=p.with_suffix('.json')
        if meta.exists():m=json.loads(meta.read_text());assert m['table_sha256']==sha(p);elapsed=m['table_seconds']
        else:
            start=time.perf_counter();rows=[]
            for world in s['worlds']:
                check();rows.append([W.rollout(s['game'],world,s['hero'],s['history'],a) for a in s['actions']])
            elapsed=time.perf_counter()-start;Q=np.array(rows,np.int16);S.B.npz(p,Q=Q,hands=np.array(s['worlds'],np.uint8),owners=s['owners'],posterior=s['posterior'],actions=np.array(s['actions']),hero=s['hero'],hand=np.array(s['hand']),history=np.array(s['history']),unseen=np.array(s['unseen']),hit=s['hit']);save(meta,{'table_seconds':elapsed,'table_sha256':sha(p),'n_worlds':len(rows),'n_actions':len(s['actions'])});W.clear_mid()
        if pos<len(pilot):rates.append(elapsed/(len(s['worlds'])*len(s['actions'])))
        save(out/'progress.json',{'utc':stamp(),'stage':'tables','complete':pos+1,'target':len(order)})
        if pos+1==len(pilot):
            forecast=4*max(rates)*work+1800;passed=forecast<=10800;save(out/'resource_gate.json',{'pilot_tables':16,'total_entries':work,'forecast_seconds':forecast,'limit_seconds':10800,'pass':passed,'timing_only':True})
            if not passed:save(out/'scope_failure.json',{'reason':'resource gate','target_contexts':256,'pilot_tables':16});log('N27 resource gate failed; primary unrun');return
    summaries={}
    for stage in BASES:
        summaries[stage]={}
        for tag in TAGS:
            counts={k:0 for k in ('contexts','relevant','indifferent','certified_safe','certified_bad','uncertified','numeric_wrong','solver_failures','moment_flags','ambiguity_flags')}
            for kid in chosen[stage][tag]['indices']:
                S.guard(frozen);folder=out/stage/tag;t=S.B.load(folder/f'{kid:07d}.npz');fp=folder/f'{kid:07d}_fit.json';cp=folder/f'{kid:07d}_certificate.json'
                if fp.exists():f=json.loads(fp.read_text())
                else:f=fit(t['owners'],t['posterior'],t['Q']);save(fp,f)
                if cp.exists():c=json.loads(cp.read_text())
                else:c=certify(t['owners'],t['posterior'],t['Q'],f);save(cp,c)
                counts['contexts']+=1;counts['relevant']+=c['decision_relevant'];counts['indifferent']+=not c['decision_relevant'];counts['certified_safe']+=c['classification']=='certified safe';counts['certified_bad']+=c['classification']=='certified inferior ideal preference';counts['uncertified']+=c['classification']=='uncertified';counts['numeric_wrong']+=F(c['numeric_true_regret_exact'])>0;counts['solver_failures']+=not f['optimizer_success'];counts['moment_flags']+=f['moment_residual_numeric']>1e-8;counts['ambiguity_flags']+=f['ambiguous'] and c['decision_relevant']
                save(out/'progress.json',{'utc':stamp(),'stage':stage,'condition':tag,'fits_complete':counts['contexts'],'target':64})
            summaries[stage][tag]=counts;save(out/stage/tag/'summary.json',counts);log(f'{stage}/{tag} complete: {counts}')
    S.full_input_check(frozen);save(out/'complete.json',{'utc':stamp(),'summaries':summaries,'n_contexts':256,'scope':'Finite fresh-key diagnostic, not independent chance/hand replication or population prevalence; all proof interpretations pending external.'})
if __name__=='__main__':main()
