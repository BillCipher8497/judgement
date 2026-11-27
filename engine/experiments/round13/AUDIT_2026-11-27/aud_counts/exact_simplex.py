"""Auditor's own dense exact (Fraction) two-phase simplex with Bland's rule.
min c.x  s.t. A x = b, x >= 0.  Returns (status, x, y, obj) where y solves the
dual from the final basis (y = c_B B^-1, rows that were dropped as redundant get 0)."""
from fractions import Fraction as F


def solve(A, b, c):
    m = len(A); n = len(c)
    A = [[F(v) for v in row] for row in A]; b = [F(v) for v in b]; c = [F(v) for v in c]
    sign = [1]*m
    for i in range(m):
        if b[i] < 0:
            A[i] = [-v for v in A[i]]; b[i] = -b[i]; sign[i] = -1
    # tableau with artificials n..n+m-1
    T = [A[i] + [F(1) if j == i else F(0) for j in range(m)] + [b[i]] for i in range(m)]
    basis = [n + i for i in range(m)]
    N = n + m

    def pivot(r, k):
        pv = T[r][k]
        T[r] = [v / pv for v in T[r]]
        for i in range(len(T)):
            if i != r and T[i][k] != 0:
                f = T[i][k]
                Ti = T[i]; Tr = T[r]
                T[i] = [Ti[j] - f*Tr[j] for j in range(N + 1)]
        basis[r] = k

    def run(cost, allowed):
        while True:
            cb = [cost[j] for j in basis]
            enter = None
            for k in range(N):
                if not allowed(k) or k in basis:
                    continue
                rc = cost[k] - sum(cb[i]*T[i][k] for i in range(len(T)) if T[i][k] != 0)
                if rc < 0:
                    enter = k; break
            if enter is None:
                return 'optimal'
            best = None
            for i in range(len(T)):
                if T[i][enter] > 0:
                    ratio = T[i][N] / T[i][enter]
                    if best is None or ratio < best[0] or (ratio == best[0] and basis[i] < basis[best[1]]):
                        best = (ratio, i)
            if best is None:
                return 'unbounded'
            pivot(best[1], enter)

    cost1 = [F(0)]*n + [F(1)]*m
    run(cost1, lambda k: True)
    if sum(T[i][N] for i in range(len(T)) if basis[i] >= n) != 0:
        return 'infeasible', None, None, None
    # drive out artificials
    drop = []
    for i in range(len(T)):
        if basis[i] >= n:
            k = next((k for k in range(n) if T[i][k] != 0 and k not in basis), None)
            if k is None:
                drop.append(i)
            else:
                pivot(i, k)
    keep = [i for i in range(len(T)) if i not in drop]
    rows_kept = keep[:]
    T[:] = [T[i] for i in keep]; basis[:] = [basis[i] for i in keep]
    cost2 = c + [F(0)]*m
    st = run(cost2, lambda k: k < n)
    if st != 'optimal':
        return st, None, None, None
    x = [F(0)]*n
    for i, j in enumerate(basis):
        x[j] = T[i][N]
    obj = sum(ci*xi for ci, xi in zip(c, x))
    # dual: y = c_B B^-1 ; B^-1 columns = artificial columns of the tableau (rows kept)
    cb = [cost2[j] for j in basis]
    y = [F(0)]*m
    for orig_pos, i_orig in enumerate(rows_kept):
        pass
    # tableau column n+i holds B^-1 e_i (in transformed-sign rows)
    for i in range(m):
        val = sum(cb[r]*T[r][n + i] for r in range(len(T)))
        y[i] = val*sign[i]
    return 'optimal', x, y, obj
