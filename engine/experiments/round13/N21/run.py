import json
import sys
from fractions import Fraction as F
from pathlib import Path

TASK = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK.parent / 'N20'))
import study as S
from exact_lp import propose
sys.path.insert(0, str(TASK))
from radius_system import build


def median(values):
    values = sorted(values)
    if not values:
        return None
    n = len(values)
    return values[n//2] if n % 2 else (values[n//2-1] + values[n//2])/2


def main():
    out = TASK / 'results'
    out.mkdir(exist_ok=True)
    gate = json.loads((TASK.parent / 'N20/results/verification.json').read_text())
    assert gate['n_complete_exact_optimality_certificates'] == 448
    source_paths = [TASK / name for name in
                    ('run.py', 'verify.py', 'radius_system.py', 'screen.py', 'verify_screen.py',
                     'self_check.py', 'PROTOCOL.md', 'BOUND_PENDING_EXTERNAL.md')]
    source_paths += [TASK.parent / 'N20/exact_lp.py', TASK.parent / 'N20/study.py']
    paths = S.inputs() + [TASK.parent / 'N20/results/verification.json']
    paths += [TASK.parent / 'N20/results' / tag / 'contexts.json' for tag in S.TAGS]
    sources = S.freeze(out, source_paths, paths)
    summaries = {}
    count = 0
    for tag, rows, previous in S.conditions():
        folder = out / tag
        folder.mkdir(exist_ok=True)
        certified_previous = {
            r['key_id']: r for r in json.loads(
                (TASK.parent / 'N20/results' / tag / 'contexts.json').read_text())}
        records = []
        for old in previous:
            S.guard(sources)
            r = rows[old['key_id']]
            path = folder / f'{r.kid:07d}.json'
            if path.exists():
                record = json.loads(path.read_text())
            else:
                difference, true, _ = S.action_data(tag, r)
                sign = 1 if true > 0 else -1
                advantage = [sign*d for d in difference]
                record = {
                    'tag': tag, 'key_id': r.kid, 'reach': r.count,
                    'true_advantage_exact': str(abs(true)),
                    'min_world_advantage': min(advantage),
                    'max_world_advantage': max(advantage),
                    'strict_wrong_belief_exists': min(advantage) < 0,
                }
                if min(advantage) > 0:
                    record.update({'certified': True, 'radius_kind': 'infinite',
                                   'radius_exact': None,
                                   'reason': 'strict pointwise dominance over every structural world'})
                else:
                    matrix, rhs = S.moment_constraints(r)
                    a, b, c = build(matrix[1:], rhs[1:], advantage)
                    cert = propose(a, b, c)
                    record['certificate'] = cert
                    record['certified'] = cert['certified']
                    if cert['certified']:
                        radius = F(cert['objective_exact'])
                        primal = [F(cert['primal'].get(str(i), '0')) for i in range(len(c))]
                        q = primal[:len(r.F)]
                        errors = [sum((F(v)*x for v, x in zip(row, q)), F(0)) - value
                                  for row, value in zip(matrix[1:], rhs[1:])]
                        margin = sum((F(v)*x for v, x in zip(advantage, q)), F(0))
                        assert max(map(abs, errors)) == radius and margin <= 0
                        assert (radius == 0) == certified_previous[r.kid]['tie_reachable']
                        record.update({
                            'radius_exact': str(radius),
                            'radius_kind': 'zero' if radius == 0 else 'positive finite',
                            'attained_advantage_exact': str(margin),
                            'marginal_errors_exact': list(map(str, errors)),
                            'attaining_belief': {str(i): str(x) for i, x in enumerate(q) if x},
                        })
                    else:
                        record.update({'radius_kind': 'uncertified', 'radius_exact': None})
                prior = certified_previous[r.kid]
                record['entire_advantage_identified_at_exact_marginals'] = prior['entire_advantage_value_identified']
                S.save(path, record)
            records.append(record)
            count += 1
            S.save(out / 'progress.json', {'utc': S.stamp(), 'contexts': count, 'target': 224})
        finite = [F(r['radius_exact']) for r in records
                  if r['certified'] and r['radius_kind'] != 'infinite']
        genuine = [F(r['radius_exact']) for r in records
                   if r['certified'] and r['strict_wrong_belief_exists']
                   and r['radius_kind'] == 'positive finite']
        summaries[tag] = {
            'n_contexts': len(records), 'reach': sum(r['reach'] for r in records),
            'n_certified': sum(r['certified'] for r in records),
            'n_infinite': sum(r['radius_kind'] == 'infinite' for r in records),
            'n_zero': sum(r['radius_kind'] == 'zero' for r in records),
            'n_positive_finite': sum(r['radius_kind'] == 'positive finite' for r in records),
            'n_strict_wrong_belief_exists': sum(r['strict_wrong_belief_exists'] for r in records),
            'minimum_positive_radius_with_strict_wrong_alternative': str(min(genuine)) if genuine else None,
            'median_finite_radius_exact': str(median(finite)) if finite else None,
            'n_entire_advantage_value_identified': sum(r['entire_advantage_identified_at_exact_marginals'] for r in records),
            'sampling_CI': None,
        }
        S.save(folder / 'contexts.json', records)
        S.save(folder / 'summary.json', summaries[tag])
    S.full_input_check(sources)
    S.save(out / 'complete.json', {
        'utc': S.stamp(), 'summaries': summaries,
        'n_certified': sum(s['n_certified'] for s in summaries.values()),
        'scope': 'Exact finite marginal-error radii, not empirical CIs or new-hand replication.'})
    S.log(TASK, 'N21 radius targets complete; separate arithmetic reader and frozen-model screen next.')


if __name__ == '__main__':
    main()
