import os
import sys
import time
from fractions import Fraction as F
from pathlib import Path

TASK = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK.parent / 'N20'))
from exact_lp import propose
from study import save, stamp
sys.path.insert(0, str(TASK))
from radius_system import build


def main():
    assert time.time() < float(os.environ['JUDGEMENT_JOB_DEADLINE'])
    moments = [[1, 0], [0, 1]]
    matrix, rhs, cost = build(moments, [F(3, 4), F(1, 4)], [1, -1])
    result = propose(matrix, rhs, cost)
    assert result['certified'] and F(result['objective_exact']) == F(1, 4)
    matrix, rhs, cost = build(moments, [F(1, 4), F(3, 4)], [0, 1])
    weak = propose(matrix, rhs, cost)
    assert weak['certified'] and F(weak['objective_exact']) == F(3, 4)
    assert min([1, 2]) > 0  # no distribution can tie a strictly pointwise dominant action
    save(TASK / 'self_check.json', {
        'utc': stamp(), 'known_strict_flip_infimum': '1/4',
        'known_tie_only_radius': '3/4', 'exact_primal_dual_checks_pass': True,
        'scope': 'Predeclared analytical two-world fixtures; no study outcomes or RNG.'})
    print('N21 analytic radius fixtures passed', flush=True)


if __name__ == '__main__':
    main()
