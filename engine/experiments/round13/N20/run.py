from study import *
from exact_lp import propose


def main():
    out = HERE / 'results'
    out.mkdir(exist_ok=True)
    sources = freeze(out, [HERE / name for name in
                           ('run.py', 'verify.py', 'study.py', 'exact_lp.py',
                            'self_check.py', 'PROTOCOL.md', 'CERTIFICATE_NOTE.md')], inputs())
    summaries = {}
    checked = 0
    for tag, rows, old in conditions():
        folder = out / tag
        folder.mkdir(exist_ok=True)
        records = []
        for prior in old:
            r = rows[prior['key_id']]
            matrix, rhs = moment_constraints(r)
            difference, true, _ = action_data(tag, r)
            record = {'tag': tag, 'key_id': r.kid, 'reach': r.count,
                      'true_difference_exact': str(true), 'endpoints': {}}
            for name, sense in (('min', 1), ('max', -1)):
                guard(sources)
                path = folder / f'{r.kid:07d}_{name}.json'
                if path.exists():
                    cert = json.loads(path.read_text())
                else:
                    cert = propose(matrix, rhs, [sense*d for d in difference])
                    cert.update({'sense': sense, 'tag': tag, 'key_id': r.kid,
                                 'n_constraints': len(matrix), 'n_worlds': len(difference),
                                 'previous_exact_value': prior['endpoints'][name]['exact_value']})
                    if cert['certified']:
                        cert['exact_value'] = str(sense*F(cert['objective_exact']))
                        cert['matches_previous_endpoint'] = (
                            F(cert['exact_value']) == F(cert['previous_exact_value']))
                    save(path, cert)
                record['endpoints'][name] = cert
                checked += 1
                save(out / 'progress.json', {'utc': stamp(), 'endpoints': checked, 'target': 448})
            good = all(e['certified'] and e['matches_previous_endpoint']
                       for e in record['endpoints'].values())
            record['fully_certified'] = good
            if good:
                lo = F(record['endpoints']['min']['exact_value'])
                hi = F(record['endpoints']['max']['exact_value'])
                record['strictly_identified'] = lo > 0 if true > 0 else hi < 0
                record['tie_reachable'] = lo <= 0 <= hi
                record['wrong_preference_reachable'] = lo < 0 if true > 0 else hi > 0
                record['entire_advantage_value_identified'] = lo == hi
            records.append(record)
        good = [r for r in records if r['fully_certified']]
        reach = sum(r['reach'] for r in records)
        tie_cost = sum((abs(F(r['true_difference_exact']))*r['reach']
                        for r in good if r['tie_reachable']), F(0)) / reach
        summaries[tag] = {
            'n_contexts': len(records), 'reach': reach,
            'n_fully_certified': len(good),
            'n_strict_identified': sum(r['strictly_identified'] for r in good),
            'n_tie_reachable': sum(r['tie_reachable'] for r in good),
            'n_wrong_preference_reachable': sum(r['wrong_preference_reachable'] for r in good),
            'n_entire_advantage_identified': sum(r['entire_advantage_value_identified'] for r in good),
            'tie_sensitive_cost_exact': str(tie_cost),
            'sampling_CI': None,
        }
        save(folder / 'contexts.json', records)
        save(folder / 'summary.json', summaries[tag])
    full_input_check(sources)
    count = sum(2*s['n_fully_certified'] for s in summaries.values())
    save(out / 'complete.json', {'utc': stamp(), 'summaries': summaries,
                                'n_endpoint_certificates_matching_N19': count,
                                'acceptance_pass': count == 448,
                                'scope': 'Exact primal-dual certificates; separate check/external review pending.'})
    log(HERE, f'N20 primary complete: {count}/448 endpoints exact and matching; separate reader next.')


if __name__ == '__main__':
    main()
