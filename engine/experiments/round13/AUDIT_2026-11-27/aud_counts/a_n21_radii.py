"""Auditor's independent N21 radius recomputation from raw N9 owner arrays + N12 Q tables.
Read-only on project; writes only to scratch."""
import json, sys
from fractions import Fraction as F
from pathlib import Path
import numpy as np
from scipy.optimize import linprog
sys.path.insert(0, str(Path(__file__).parent))
from exact_simplex import solve

ROOT = Path(r'C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments')
OUT = Path(__file__).parent
TAGS = ('S2R4n2_t0', 'S2R4n2_t-1', 'S3R4n3_t0', 'S3R4n3_t-1')


def my_rows(tag):
    with np.load(ROOT/'round12/N9/results'/tag/'data.npz') as d:
        d = {k: d[k] for k in ('ids', 'card_offset', 'owner_offset', 'reach_offset', 'owners', 'posterior', 'count')}
    out = {}
    for j, kid in enumerate(d['ids']):
        a, b = int(d['card_offset'][j]), int(d['card_offset'][j+1]); U = b - a
        f0, f1 = int(d['owner_offset'][j]), int(d['owner_offset'][j+1])
        r0, r1 = int(d['reach_offset'][j]), int(d['reach_offset'][j+1])
        out[int(kid)] = (d['owners'][f0:f1].reshape(-1, U).astype(int), d['posterior'][r0:r1].astype(int), int(d['count'][j]))
    return out


def moments(Fm, post, count):
    W, U = Fm.shape
    M = []; bvec = []
    for c in range(U):
        for o in range(3):
            row = [int(v == o) for v in Fm[:, c]]
            M.append(row); bvec.append(F(sum(row[i] for i in post), count))
    return M, bvec


def lp_full(M, bvec, g):
    """Build full standard-form LP columns: q(W), eps, s+(m), s-(m), s_g."""
    W = len(g); m = len(M)
    rows = 1 + 2*m + 1
    cols = []  # list of column vectors with costs
    for w in range(W):
        col = [1] + [M[i][w] for i in range(m)] + [-M[i][w] for i in range(m)] + [g[w]]
        cols.append((0, col))
    cols.append((1, [0] + [-1]*m + [-1]*m + [0]))
    for i in range(m):
        e = [0]*rows; e[1+i] = 1; cols.append((0, e))
    for i in range(m):
        e = [0]*rows; e[1+m+i] = 1; cols.append((0, e))
    e = [0]*rows; e[-1] = 1; cols.append((0, e))
    rhs = [F(1)] + list(bvec) + [-v for v in bvec] + [F(0)]
    return cols, rhs


def certify(M, bvec, g, support_init):
    W = len(g); m = len(M)
    cols, rhs = lp_full(M, bvec, g)
    S = sorted(set(support_init))
    for it in range(50):
        idx = S + list(range(W, len(cols)))
        A = [[cols[k][1][r] for k in idx] for r in range(len(rhs))]
        c = [cols[k][0] for k in idx]
        st, x, y, obj = solve(A, rhs, c)
        assert st == 'optimal', st
        # full dual feasibility check over every column of the FULL LP
        viol = []
        for k, (ck, col) in enumerate(cols):
            rc = ck - sum(y[r]*col[r] for r in range(len(rhs)) if col[r])
            if rc < 0:
                viol.append((rc, k))
        dual_obj = sum(yr*br for yr, br in zip(y, rhs))
        if not viol:
            q = [F(0)]*W
            for pos, k in enumerate(idx):
                if k < W:
                    q[k] = x[pos]
            eps = x[S.__len__()]
            # independent primal recheck on full constraints
            assert all(v >= 0 for v in q) and sum(q) == 1
            err = [sum((F(M[i][w])*q[w] for w in range(W) if q[w]), F(0)) - bvec[i] for i in range(m)]
            gq = sum((g[w]*q[w] for w in range(W) if q[w]), F(0))
            assert gq <= 0
            assert max(abs(e) for e in err) == obj == eps
            assert dual_obj == obj
            return obj, q, gq, it
        viol.sort()
        S = sorted(set(S) | {k for _, k in viol[:20] if k < W})
    raise RuntimeError('no convergence')


def main():
    res = {}
    for tag in TAGS:
        rows = my_rows(tag)
        keys = [rec['key_id'] for rec in json.loads((ROOT/'round13/N19/results'/tag/'contexts.json').read_text())]
        n19 = {rec['key_id']: rec for rec in json.loads((ROOT/'round13/N19/results'/tag/'contexts.json').read_text())}
        out = []
        for kid in keys:
            Fm, post, count = rows[kid]
            with np.load(ROOT/'round12/N12/results'/tag/f'{kid:07d}.npz') as d:
                Q = d['Q'].astype(int); p12 = d['posterior'].astype(int)
            assert len(Q) == len(Fm) and np.array_equal(p12, post) and len(post) == count == len(set(post.tolist()))
            diff = [int(Q[w, 1] - Q[w, 0]) for w in range(len(Q))]
            true = F(sum(diff[i] for i in post), count)
            assert true != 0
            s = 1 if true > 0 else -1
            g = [s*v for v in diff]
            rec = {'key': kid, 'reach': count, 'W': len(g), 'U': Fm.shape[1], 'min_g': min(g), 'max_g': max(g),
                   'better_action': 1 if s > 0 else 0, 'n19_better': n19[kid].get('true_better_action_index'),
                   'n19_identified': n19[kid].get('identified_by_marginals')}
            if min(g) > 0:
                rec.update(kind='infinite', radius=None)
            else:
                M, bvec = moments(Fm, post, count)
                # float warm start (HiGHS) on full LP: vars q, eps
                W = len(g); m = len(M)
                Mn = np.array(M, float); bn = np.array([float(v) for v in bvec])
                A_ub = np.vstack([np.hstack([Mn, -np.ones((m, 1))]), np.hstack([-Mn, -np.ones((m, 1))]),
                                  np.hstack([np.array(g, float)[None, :], np.zeros((1, 1))])])
                b_ub = np.concatenate([bn, -bn, [0.]])
                A_eq = np.hstack([np.ones((1, W)), np.zeros((1, 1))])
                lp = linprog(np.r_[np.zeros(W), 1.], A_ub=A_ub, b_ub=b_ub, A_eq=A_eq, b_eq=[1.], bounds=(0, None), method='highs')
                sup = [w for w in range(W) if lp.x[w] > 1e-12] + [w for w in range(W) if g[w] <= 0][:5]
                radius, q, gq, its = certify(M, bvec, g, sup)
                rec.update(kind='zero' if radius == 0 else 'positive finite', radius=str(radius),
                           attained_gq=str(gq), cg_iters=its, float_obj=float(lp.fun))
            # compare to N21 saved record
            n21 = json.loads((ROOT/'round13/N21/results'/tag/f'{kid:07d}.json').read_text())
            rec['n21_kind'] = n21['radius_kind']; rec['n21_radius'] = n21['radius_exact']
            rec['match'] = (rec['kind'] == n21['radius_kind'] and rec['radius'] == n21['radius_exact']
                            and rec['min_g'] == n21['min_world_advantage'] and rec['max_g'] == n21['max_world_advantage']
                            and (rec['min_g'] < 0) == n21['strict_wrong_belief_exists'])
            out.append(rec)
            print(tag, kid, rec['kind'], rec['radius'], rec['match'], flush=True)
        res[tag] = out
    (OUT/'a_n21_radii.json').write_text(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
