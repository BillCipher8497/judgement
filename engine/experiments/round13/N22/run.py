from study22 import *
import time


def main():
    out = TASK / 'results'
    out.mkdir(exist_ok=True)
    source_files = [TASK / name for name in
                    ('run.py', 'verify.py', 'study22.py', 'self_check.py', 'PROTOCOL.md')]
    source_files += [TASK.parent / 'N20/exact_lp.py', TASK.parent / 'N20/study.py',
                     S.ROUND12 / 'N2/reference.py', S.ROUND12 / 'N9/n9lib.py',
                     S.B.ENGINE / 'experiments/round9/D3/bounded_ta.py',
                     S.B.ENGINE / 'judgement/cfr/toy.py', S.B.ENGINE / 'judgement/cfr/heuristics.py']
    input_files = []
    for tag in TAGS:
        input_files += [S.ROUND12 / 'N2/results' / tag / 'posterior_supports.npz',
                         S.ROUND12 / 'N2/results' / tag / 'posterior_manifest.json',
                         S.ROUND12 / 'N11/results' / tag / 'selection.json']
    frozen = S.freeze(out, source_files, input_files)
    assert np.__version__ == '2.5.4'
    data = {tag: corpus(tag) for tag in TAGS}
    selectors = {tag: selection(tag, d) for tag, d in data.items()}
    path = out / 'selection.json'
    if path.exists():
        assert json.loads(path.read_text()) == json.loads(json.dumps(selectors))
    else:
        S.save(path, selectors)
    structures = {(tag, kid): structure(tag, kid, data[tag])
                  for tag in TAGS for kid in selectors[tag]['indices']}
    total_work = sum(len(s['worlds'])*len(s['actions']) for s in structures.values())
    pilot = [(tag, kid) for tag in TAGS for kid in selectors[tag]['pilot_indices']]
    order = pilot + [key for key in structures if key not in pilot]
    rates = []
    completed = 0
    for position, (tag, kid) in enumerate(order):
        S.guard(frozen)
        s = structures[tag, kid]
        folder = out / tag
        folder.mkdir(exist_ok=True)
        path = folder / f'{kid:07d}.npz'
        meta_path = path.with_suffix('.json')
        if meta_path.exists():
            meta = json.loads(meta_path.read_text())
            assert meta['table_sha256'] == S.sha(path)
            elapsed = meta['table_seconds']
        else:
            tick = time.perf_counter()
            Q = []
            for world in s['worlds']:
                S.check()
                Q.append([rollout(s['game'], world, s['hero'], s['history'], a)
                          for a in s['actions']])
            elapsed = time.perf_counter()-tick
            Q = np.array(Q, np.int16)
            assert set(Q.ravel().tolist()) <= {0, s['hit']}
            arrays = {'Q': Q, 'hands': np.array(s['worlds'], np.uint8),
                      'owners': s['owners'], 'posterior': s['posterior'],
                      'actions': np.array(s['actions']), 'hero': s['hero'],
                      'hand': np.array(s['hand']), 'history': np.array(s['history']),
                      'unseen': np.array(s['unseen']), 'hit': s['hit']}
            if path.exists():
                old = S.B.load(path)
                for k, v in arrays.items():
                    np.testing.assert_array_equal(old[k], v)
            else:
                S.B.npz(path, **arrays)
            S.save(meta_path, {'tag': tag, 'key_id': kid, 'table_seconds': elapsed,
                               'table_sha256': S.sha(path), 'n_worlds': len(s['worlds']),
                               'n_actions': len(s['actions']), 'utc': S.stamp()})
            clear_mid()
        completed += 1
        if position < len(pilot):
            rates.append(elapsed/(len(s['worlds'])*len(s['actions'])))
        S.save(out / 'progress.json', {'stage': 'tables', 'contexts': completed,
                                       'target': len(order), 'utc': S.stamp()})
        if completed == len(pilot):
            forecast = 2*max(rates)*total_work + 900
            gate_path = out / 'resource_gate.json'
            if gate_path.exists():
                gate = json.loads(gate_path.read_text())
            else:
                gate = {'pilot_contexts': len(pilot), 'forecast_seconds': forecast,
                        'limit_seconds': 3600, 'pass': forecast < 3600,
                        'scope': 'Timing-only resource estimate, no scientific outcome selection.'}
                S.save(gate_path, gate)
            if not gate['pass']:
                S.save(out / 'scope_failure.json', {'reason': 'predeclared resource gate',
                                                   'n_pilot_tables': completed,
                                                   'n_target_contexts': len(order)})
                S.log(TASK, 'N22 pilot resource gate failed; no scientific null inferred.')
                return
    summaries = {}
    for tag in TAGS:
        records = []
        for kid in selectors[tag]['indices']:
            S.guard(frozen)
            table = S.B.load(out / tag / f'{kid:07d}.npz')
            Q, post = table['Q'], table['posterior']
            values = [F(sum(int(v) for v in Q[post, a]), len(post)) for a in range(Q.shape[1])]
            best = max(values)
            r = SimpleNamespace(F=table['owners'], posterior=post, count=len(post))
            A, b = S.moment_constraints(r)
            cases = []
            for inferior, value in enumerate(values):
                if value == best:
                    continue
                matrix, rhs, cost = maximum_margin_system(A, b, Q, inferior, int(table['hit']))
                cert = propose(matrix, rhs, cost)
                case = {'action_index': inferior, 'true_regret_exact': str(best-value),
                        'certificate': cert}
                if cert['certified']:
                    margin = -F(cert['objective_exact'])-int(table['hit'])
                    case['maximum_unique_winner_margin_exact'] = str(margin)
                    case['classification'] = 'strict inferior winner' if margin > 0 else 'top tie' if margin == 0 else 'excluded from top'
                else:
                    case['classification'] = 'uncertified'
                cases.append(case)
                S.save(out / tag / f'{kid:07d}_action{inferior}.json', case)
            record = {'key_id': kid, 'reach': len(post), 'actions': table['actions'].tolist(),
                      'true_values_exact': list(map(str, values)), 'cases': cases,
                      'no_true_inferior_action': not cases,
                      'strict_wrong_winner_possible': any(c['classification'] == 'strict inferior winner' for c in cases),
                      'top_tie_possible': any(c['classification'] == 'top tie' for c in cases)}
            records.append(record)
            S.save(out / 'progress.json', {'stage': 'margin_certificates', 'tag': tag,
                                           'contexts': len(records), 'target': len(selectors[tag]['indices']), 'utc': S.stamp()})
        summary = {'n_contexts': len(records), 'reach': sum(r['reach'] for r in records),
                   'n_no_true_inferior_action': sum(r['no_true_inferior_action'] for r in records),
                   'n_decision_relevant': sum(not r['no_true_inferior_action'] for r in records),
                   'n_strict_wrong_winner_possible': sum(r['strict_wrong_winner_possible'] for r in records),
                   'n_top_tie_possible': sum(r['top_tie_possible'] for r in records),
                   'n_uncertified_action_cases': sum(c['classification'] == 'uncertified' for r in records for c in r['cases']),
                   'sampling_CI': None}
        S.save(out / tag / 'contexts.json', records)
        S.save(out / tag / 'summary.json', summary)
        summaries[tag] = summary
    S.full_input_check(frozen)
    S.save(out / 'complete.json', {'utc': S.stamp(), 'summaries': summaries,
                                 'n_contexts': len(order),
                                 'scope': 'Fixed private continuation, known stage-stratified toy subset; no population CI or belief-adaptive BR claim.'})
    S.log(TASK, 'N22 exact tables/marginal-consistent wrong-winner margins complete; separate check next.')


if __name__ == '__main__':
    main()
