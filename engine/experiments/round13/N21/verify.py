"""Independent exact radius certificates, rebuilt without the LP builder."""
import json
import os
import sys
import time
from fractions import Fraction as F
from pathlib import Path

TASK = Path(__file__).resolve().parent
ROUND12 = TASK.parents[1] / 'round12'
sys.path.insert(0, str(ROUND12 / 'N9'))
import n9lib as B
from common import save, sha, stamp, log


def main():
    frozen = json.loads((TASK / 'results/sources.json').read_text())
    for group in ('sources', 'inputs'):
        assert all(sha(Path(p)) == value for p, value in frozen[group].items())
    summaries = json.loads((TASK / 'results/complete.json').read_text())['summaries']
    count = finite_count = infinite_count = 0
    for tag in B.TAGS:
        rows = {r.kid: r for r in B.rows(B.load(ROUND12 / 'N9/results' / tag / 'data.npz'))}
        old = json.loads((TASK.parent / 'N20/results' / tag / 'contexts.json').read_text())
        records = json.loads((TASK / 'results' / tag / 'contexts.json').read_text())
        assert [r['key_id'] for r in records] == [r['key_id'] for r in old]
        finite = []
        genuine = []
        kinds = {'infinite': 0, 'zero': 0, 'positive finite': 0}
        for previous, result in zip(old, records):
            assert time.time() < float(os.environ['JUDGEMENT_JOB_DEADLINE'])
            r = rows[result['key_id']]
            payoff = B.load(ROUND12 / 'N12/results' / tag / f'{r.kid:07d}.npz')['Q']
            diff = [int(v[1]) - int(v[0]) for v in payoff]
            true = sum((F(diff[int(i)], r.count) for i in r.posterior), F(0))
            g = [d if true > 0 else -d for d in diff]
            assert result['certified'] and result['min_world_advantage'] == min(g)
            assert result['max_world_advantage'] == max(g)
            assert result['strict_wrong_belief_exists'] == (min(g) < 0)
            if min(g) > 0:
                assert result['radius_kind'] == 'infinite' and result['radius_exact'] is None
                infinite_count += 1
            else:
                cert = result['certificate']
                assert cert['certified']
                W = len(r.F)
                J = 3*r.F.shape[1]
                nvars = W + 1 + 2*J + 1
                x = [F(cert['primal'].get(str(i), '0')) for i in range(nvars)]
                y = list(map(F, cert['dual']))
                assert len(y) == 2*J + 2 and min(x) >= 0
                q, epsilon = x[:W], x[W]
                assert sum(q) == 1
                moment = []
                target = []
                for c in range(r.F.shape[1]):
                    for owner in range(3):
                        moment.append(sum((q[w] for w, a in enumerate(r.F) if a[c] == owner), F(0)))
                        target.append(F(sum(int(r.F[int(i), c] == owner) for i in r.posterior), r.count))
                for j, (actual, truth) in enumerate(zip(moment, target)):
                    assert actual - epsilon + x[W+1+2*j] == truth
                    assert -actual - epsilon + x[W+2+2*j] == -truth
                    assert y[1+2*j] <= 0 and y[2+2*j] <= 0
                advantage = sum((F(v)*a for v, a in zip(g, q)), F(0))
                assert advantage + x[-1] == 0 and y[-1] <= 0
                for w, owners in enumerate(r.F):
                    bound = y[0] + g[w]*y[-1]
                    for c, owner in enumerate(owners):
                        j = 3*c + int(owner)
                        bound += y[1+2*j] - y[2+2*j]
                    assert bound <= 0, (tag, r.kid, w, 'dual q column')
                assert -sum(y[1:-1]) <= 1, (tag, r.kid, 'dual epsilon column')
                bound = y[0] + sum((b*(y[1+2*j]-y[2+2*j])
                                    for j, b in enumerate(target)), F(0))
                assert epsilon == bound == F(cert['objective_exact']) == F(result['radius_exact'])
                errors = [a-b for a, b in zip(moment, target)]
                assert list(map(str, errors)) == result['marginal_errors_exact']
                assert max(map(abs, errors)) == epsilon
                assert advantage == F(result['attained_advantage_exact']) <= 0
                assert (epsilon == 0) == previous['tie_reachable']
                finite.append(epsilon)
                if min(g) < 0 and epsilon > 0:
                    genuine.append(epsilon)
                finite_count += 1
            kinds[result['radius_kind']] += 1
            count += 1
        summary = summaries[tag]
        assert summary['n_contexts'] == summary['n_certified'] == len(records)
        assert summary['n_zero'] == kinds['zero']
        assert summary['n_infinite'] == kinds['infinite']
        assert summary['n_positive_finite'] == kinds['positive finite']
        assert summary['n_strict_wrong_belief_exists'] == sum(r['strict_wrong_belief_exists'] for r in records)
        assert summary['n_entire_advantage_value_identified'] == sum(r['entire_advantage_value_identified'] for r in old)
        minimum = str(min(genuine)) if genuine else None
        assert summary['minimum_positive_radius_with_strict_wrong_alternative'] == minimum
        ordered = sorted(finite)
        med = None if not ordered else (ordered[len(ordered)//2] if len(ordered) % 2
                                        else (ordered[len(ordered)//2-1]+ordered[len(ordered)//2])/2)
        assert summary['median_finite_radius_exact'] == (str(med) if med is not None else None)
    assert count == 224
    save(TASK / 'results/verification.json', {
        'utc': stamp(), 'n_contexts': count, 'n_finite_primal_dual_certificates': finite_count,
        'n_pointwise_infinite_radius_certificates': infinite_count,
        'all_exact_constraints_duals_gaps_aggregates_pass': True,
        'source_sha256': sha(Path(__file__)),
        'scope': 'Independent Fraction-only Codex reader, new artifacts/interpretation pending external audit.'})
    log(TASK, 'N21 separate arithmetic reader passed all 224 radii/dominance certificates.')


if __name__ == '__main__':
    main()
