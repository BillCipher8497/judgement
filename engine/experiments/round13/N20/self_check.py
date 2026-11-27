from study import *
from exact_lp import certificate_checks, propose


def main():
    check()
    matrix, rhs, cost = [[1, 1]], [F(1)], [0, 1]
    assert certificate_checks(matrix, rhs, cost, [F(1), F(0)], [F(0)])[0]
    assert not certificate_checks(matrix, rhs, cost, [F(0), F(1)], [F(0)])[0]
    assert not certificate_checks(matrix, rhs, cost, [F(1), F(0)], [F(2)])[0]
    result = propose(matrix, rhs, cost)
    assert result['certified'] and F(result['objective_exact']) == 0
    maximum = propose(matrix, rhs, [0, -1])
    assert maximum['certified'] and F(maximum['objective_exact']) == -1
    save(HERE / 'self_check.json', {
        'utc': stamp(), 'nonoptimal_feasible_primal_rejected': True,
        'infeasible_dual_rejected': True, 'minimum_maximum_proposals_pass': True,
        'scope': 'Analytical synthetic LP only, before new study outcomes; no RNG.'})
    print('N20 exact optimality negative controls passed', flush=True)


if __name__ == '__main__':
    main()
