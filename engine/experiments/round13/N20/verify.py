"""Independent Fraction-only optimality reader; no SciPy or primary LP helper."""
import json
import os
import sys
import time
from fractions import Fraction as F
from pathlib import Path

TASK = Path(__file__).resolve().parent
ROUND13 = TASK.parent
ROUND12 = ROUND13.parent / 'round12'
sys.path.insert(0, str(ROUND12 / 'N9'))
import n9lib as B
from common import save, sha, stamp, log


def main():
    sources = json.loads((TASK / 'results/sources.json').read_text())
    for group in ('sources', 'inputs'):
        assert all(sha(Path(path)) == value for path, value in sources[group].items())
    total = 0
    summaries = {}
    for tag in B.TAGS:
        rows = {r.kid: r for r in B.rows(B.load(ROUND12 / 'N9/results' / tag / 'data.npz'))}
        old = json.loads((ROUND13 / 'N19/results' / tag / 'contexts.json').read_text())
        records = json.loads((TASK / 'results' / tag / 'contexts.json').read_text())
        assert [r['key_id'] for r in records] == [r['key_id'] for r in old]
        strict = ties = wrong = constant = 0
        tie_cost = F(0)
        reach = 0
        for previous, current in zip(old, records):
            assert time.time() < float(os.environ['JUDGEMENT_JOB_DEADLINE'])
            r = rows[previous['key_id']]
            data = B.load(ROUND12 / 'N12/results' / tag / f'{r.kid:07d}.npz')
            hero, hand, history = B.decode(r.key)
            g = B.game(tag)
            unseen = [c for c in g.deck if c not in hand and c not in history[4:]]
            opponents = [(hero+k) % 4 for k in (1, 2, 3)]
            # Independently confirm payoff-table rows use the same world ordering.
            for w, hands in enumerate(data['hands']):
                assert tuple(map(int, hands[hero])) == hand
                owner = [next(k for k, seat in enumerate(opponents)
                              if c in hands[seat]) for c in unseen]
                assert owner == r.F[w].tolist()
            difference = [F(int(a[1]) - int(a[0])) for a in data['Q']]
            true = sum((difference[int(i)]/r.count for i in r.posterior), F(0))
            assert true and current['reach'] == r.count
            marginal = [[F(sum(int(r.F[int(i), c] == k) for i in r.posterior), r.count)
                         for k in range(3)] for c in range(len(unseen))]
            rhs = [F(1)] + [v for card in marginal for v in card]
            endpoints = {}
            for name, sense in (('min', 1), ('max', -1)):
                cert = current['endpoints'][name]
                assert cert == json.loads((TASK / 'results' / tag /
                                          f'{r.kid:07d}_{name}.json').read_text())
                assert cert['certified'] and cert['matches_previous_endpoint']
                primal = [F(cert['primal'].get(str(i), '0')) for i in range(len(r.F))]
                dual = list(map(F, cert['dual']))
                assert len(dual) == len(rhs) and min(primal) >= 0 and sum(primal) == 1
                for c in range(len(unseen)):
                    for k in range(3):
                        assert sum((primal[w] for w, a in enumerate(r.F) if a[c] == k), F(0)) == marginal[c][k]
                for w, owners in enumerate(r.F):
                    bound = dual[0] + sum((dual[1 + 3*c + int(k)]
                                           for c, k in enumerate(owners)), F(0))
                    assert bound <= sense*difference[w], (tag, r.kid, name, 'dual inequality', w)
                primal_value = sense*sum((x*d for x, d in zip(primal, difference)), F(0))
                dual_value = sum((b*y for b, y in zip(rhs, dual)), F(0))
                assert primal_value == dual_value == F(cert['objective_exact'])
                endpoints[name] = sense*primal_value
                assert endpoints[name] == F(previous['endpoints'][name]['exact_value'])
                total += 1
            lo, hi = endpoints['min'], endpoints['max']
            assert lo <= true <= hi
            strict += lo > 0 if true > 0 else hi < 0
            wrong += lo < 0 if true > 0 else hi > 0
            constant += lo == hi
            if lo <= 0 <= hi:
                ties += 1
                tie_cost += abs(true)*r.count
            reach += r.count
        summary = json.loads((TASK / 'results' / tag / 'summary.json').read_text())
        assert summary['n_contexts'] == summary['n_fully_certified'] == len(old)
        assert (summary['n_strict_identified'], summary['n_tie_reachable'],
                summary['n_wrong_preference_reachable'], summary['n_entire_advantage_identified']) == (strict, ties, wrong, constant)
        assert F(summary['tie_sensitive_cost_exact']) == tie_cost/reach
        summaries[tag] = summary
        save(TASK / 'results/verification_progress.json', {'utc': stamp(), 'endpoints_checked': total})
    assert total == 448
    save(TASK / 'results/verification.json', {
        'utc': stamp(), 'n_complete_exact_optimality_certificates': total,
        'all_original_endpoints_match': True, 'summaries': summaries,
        'source_sha256': sha(Path(__file__)),
        'scope': 'Independent Fraction-only Codex reader; all-world dual bounds and zero gaps, not external approval.'})
    log(TASK, 'N20 separate reader passed all 448 exact primal-dual optimality certificates.')


if __name__ == '__main__':
    main()
