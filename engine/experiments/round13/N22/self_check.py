from study22 import *


def main():
    S.check()
    Q = np.array([[10, 0], [0, 10]])
    matrix, rhs, cost = maximum_margin_system([[1, 1]], [F(1)], Q, 1, 10)
    free = propose(matrix, rhs, cost)
    assert free['certified'] and -F(free['objective_exact'])-10 == 10
    matrix, rhs, cost = maximum_margin_system(
        [[1, 1], [1, 0], [0, 1]], [F(1), F(3, 4), F(1, 4)], Q, 1, 10)
    pinned = propose(matrix, rhs, cost)
    assert pinned['certified'] and -F(pinned['objective_exact'])-10 == -5
    S.save(TASK / 'self_check.json', {
        'utc': S.stamp(), 'free_belief_maximum_margin': '10',
        'pinned_belief_maximum_margin': '-5',
        'all_exact_certificates_pass': True, 'scope': 'Analytical fixtures only; no study outcomes.'})
    print('N22 analytical maximum-margin fixtures passed', flush=True)


if __name__ == '__main__':
    main()
