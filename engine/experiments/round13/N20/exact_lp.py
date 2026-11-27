"""Floating proposals, accepted only by exact primal/dual/gap checks."""
from fractions import Fraction as F

DENOMINATOR_LIMIT = 10**6


def rational_solution(matrix, rhs, approximate):
    """Solve exactly, fixing free variables to a declared rational proposal."""
    width = len(approximate)
    rows = [[F(v) for v in row] + [F(value)]
            for row, value in zip(matrix, rhs)]
    pivot_columns = []
    top = 0
    for column in range(width):
        pivot = next((i for i in range(top, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[top], rows[pivot] = rows[pivot], rows[top]
        scale = rows[top][column]
        rows[top] = [v / scale for v in rows[top]]
        for i in range(len(rows)):
            if i != top and rows[i][column]:
                scale = rows[i][column]
                rows[i] = [a - scale*b for a, b in zip(rows[i], rows[top])]
        pivot_columns.append(column)
        top += 1
    if any(not any(row[:width]) and row[-1] for row in rows):
        return None
    solution = [F(float(v)).limit_denominator(DENOMINATOR_LIMIT)
                for v in approximate]
    free = set(range(width)) - set(pivot_columns)
    for i, column in enumerate(pivot_columns):
        solution[column] = rows[i][-1] - sum(
            (rows[i][j]*solution[j] for j in free), F(0))
    return solution


def primal_ok(matrix, rhs, primal):
    return (all(v >= 0 for v in primal)
            and all(sum((F(a)*v for a, v in zip(row, primal)), F(0)) == b
                    for row, b in zip(matrix, rhs)))


def certificate_checks(matrix, rhs, cost, primal, dual):
    if not primal_ok(matrix, rhs, primal):
        return False, 'primal infeasible', None
    reduced = [F(c) - sum((F(row[j])*y for row, y in zip(matrix, dual)), F(0))
               for j, c in enumerate(cost)]
    if any(v < 0 for v in reduced):
        return False, 'dual infeasible', None
    value = sum((F(c)*x for c, x in zip(cost, primal)), F(0))
    bound = sum((F(b)*y for b, y in zip(rhs, dual)), F(0))
    if value != bound:
        return False, 'nonzero exact primal-dual gap', value - bound
    return True, 'exact optimum', value


def propose(matrix, rhs, cost):
    import numpy as np
    from scipy.optimize import linprog

    lp = linprog(np.array(cost, float), A_eq=np.array(matrix, float),
                 b_eq=np.array([float(v) for v in rhs]), bounds=(0, None),
                 method='highs-ds', options={'threads': 1})
    result = {'floating_success': bool(lp.success), 'floating_message': str(lp.message)}
    if not lp.success:
        return result | {'certified': False, 'reason': 'no floating proposal'}
    primal = [F(float(v)).limit_denominator(DENOMINATOR_LIMIT) for v in lp.x]
    if not primal_ok(matrix, rhs, primal):
        support = [i for i, value in enumerate(lp.x) if value > 1e-10]
        restricted = [[row[i] for i in support] for row in matrix]
        values = rational_solution(restricted, rhs, [lp.x[i] for i in support])
        if values is None:
            return result | {'certified': False, 'reason': 'primal reconstruction failed'}
        primal = [F(0)] * len(cost)
        for i, value in zip(support, values):
            primal[i] = value
    dual = [F(float(v)).limit_denominator(DENOMINATOR_LIMIT)
            for v in lp.eqlin.marginals]
    ok, reason, value = certificate_checks(matrix, rhs, cost, primal, dual)
    method = 'bounded-denominator proposal'
    if not ok:
        support = [i for i, value in enumerate(primal) if value > 0]
        equations = [[row[i] for row in matrix] for i in support]
        dual = rational_solution(equations, [cost[i] for i in support],
                                 lp.eqlin.marginals)
        method = 'exact complementary-slackness reconstruction'
        if dual is None:
            return result | {'certified': False, 'reason': 'dual reconstruction failed'}
        ok, reason, value = certificate_checks(matrix, rhs, cost, primal, dual)
    return result | {
        'certified': ok, 'reason': reason, 'reconstruction': method,
        'primal': {str(i): str(x) for i, x in enumerate(primal) if x},
        'dual': list(map(str, dual)),
        'objective_exact': str(value) if ok else None,
        'floating_objective': float(lp.fun),
    }
