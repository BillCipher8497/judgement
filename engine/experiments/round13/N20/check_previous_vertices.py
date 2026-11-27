"""Recheck all saved N19 primals, separately from the new optimal primals."""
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
from common import save, sha, stamp


def main():
    frozen = json.loads((TASK / 'results/sources.json').read_text())
    assert all(sha(Path(p)) == value for p, value in frozen['inputs'].items())
    checked = 0
    for tag in B.TAGS:
        rows = {r.kid: r for r in B.rows(B.load(ROUND12 / 'N9/results' / tag / 'data.npz'))}
        previous = json.loads((TASK.parent / 'N19/results' / tag / 'contexts.json').read_text())
        for record in previous:
            assert time.time() < float(os.environ['JUDGEMENT_JOB_DEADLINE'])
            r = rows[record['key_id']]
            data = B.load(ROUND12 / 'N12/results' / tag / f'{r.kid:07d}.npz')
            for name in ('min', 'max'):
                old = record['endpoints'][name]
                q = [F(old['support'].get(str(i), '0')) for i in range(len(r.F))]
                assert min(q) >= 0 and sum(q) == 1
                for c in range(r.F.shape[1]):
                    for k in range(3):
                        marginal = sum((q[w] for w, owners in enumerate(r.F) if owners[c] == k), F(0))
                        target = F(sum(int(r.F[int(i), c] == k) for i in r.posterior), r.count)
                        assert marginal == target
                value = sum((p*int(payoff[1]-payoff[0]) for p, payoff in zip(q, data['Q'])), F(0))
                new = json.loads((TASK / 'results' / tag / f'{r.kid:07d}_{name}.json').read_text())
                assert value == F(old['exact_value']) == F(new['exact_value'])
                checked += 1
    assert checked == 448
    save(TASK / 'results/previous_vertex_check.json', {
        'utc': stamp(), 'n_original_N19_primals_reconstructed_exactly': checked,
        'all_feasibility_objectives_and_new_optimal_values_match': True,
        'source_sha256': sha(Path(__file__)),
        'scope': 'Old primal witnesses rechecked separately; new dual certificates establish their optimality.'})
    print('All 448 original N19 primal vertices also pass exact rechecking', flush=True)


if __name__ == '__main__':
    main()
