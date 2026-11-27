# Independent N29 audit reader. Exact Fractions; own fixed-point rigorous exp; no N29 code imported.
import json, sys, hashlib, math
from fractions import Fraction as F
from pathlib import Path
import numpy as np

R = Path(sys.argv[1])  # round13 dir
N27 = R / 'N27/results'; N29 = R / 'N29/results'
CASES = [('screen', 2296, 'screen_S3R4n3_t-1_0002296.json'),
         ('screen', 2699, 'screen_S3R4n3_t-1_0002699.json'),
         ('confirmation', 233, 'confirmation_S3R4n3_t-1_0000233.json')]
BETAS = [F(0), F(1, 4), F(1, 2), F(1), F(2), F(4), F(8), F(16)]
LAMS = [F(0), F(1, 100), F(1, 20), F(1, 10), F(1, 4), F(1, 2), F(1)]

# ---------- rigorous exp via integer fixed point (own implementation) ----------
P = 400
ONE = 1 << P
def cdiv(a, b): return -((-a) // b)
# e bounds: sum_{k<=80} 1/k! + remainder <= 2/81!
def _e_bounds():
    lo = hi = 0; t_lo = t_hi = ONE
    lo += t_lo; hi += t_hi
    for k in range(1, 81):
        t_lo = t_lo // k; t_hi = cdiv(t_hi, k); lo += t_lo; hi += t_hi
    hi += cdiv(2 * ONE, math.factorial(81)) + 1
    return lo, hi
E_LO, E_HI = _e_bounds()
def fmul_lo(a, b): return (a * b) >> P
def fmul_hi(a, b): return cdiv(a * b, ONE)
def exp_bounds(x):
    """x: Fraction <= 0. returns (lo, hi) fixed-point ints with lo/ONE <= exp(x) <= hi/ONE."""
    n = math.floor(x); f = x - n  # f in [0,1)
    # exp(f) Taylor, all terms nonnegative
    lo = hi = ONE; tl = th = ONE
    for k in range(1, 81):
        tl = (tl * f.numerator) // (f.denominator * k)
        th = cdiv(th * f.numerator, f.denominator * k)
        lo += tl; hi += th
    hi += cdiv(3 * ONE, math.factorial(81)) + 1
    m = -n  # exp(x) = exp(f) / e^m
    el, eh = ONE, ONE
    for _ in range(m):
        el = fmul_lo(el, E_LO); eh = fmul_hi(eh, E_HI)
    # divide: lo/eh, hi/el in fixed point
    return (lo * ONE) // eh, cdiv(hi * ONE, el)

def ratio_iv(nl, nu, zl, zu):
    c = [F(a, b) for a in (nl, nu) for b in (zl, zu)]
    return min(c), max(c)

def load_ctx(stage, key):
    z = np.load(N27 / stage / 'S3R4n3_t-1' / f'{key:07d}.npz', allow_pickle=False)
    return [list(map(int, r)) for r in z['Q']], [list(map(int, r)) for r in z['owners']], list(map(int, z['posterior'])), list(map(int, z['actions']))

def marg(owners, w):
    """w: list of weights (Fraction) summing to Z; returns dict (card,holder)->sum."""
    m = {}
    for row, x in zip(owners, w):
        for j, h in enumerate(row):
            m[(j, h)] = m.get((j, h), 0) + x
    return m

out = {'cases': []}
for stage, key, fn in CASES:
    Q, owners, post, actions = load_ctx(stage, key)
    wit = json.loads((N27 / 'witnesses' / fn).read_text())
    tab = wit['table']
    assert tab['Q'] == Q and tab['owners'] == owners and tab['posterior'] == post, 'witness table != npz'
    rec = json.loads((N29 / fn).read_text())
    nW, nA, nC = len(Q), len(Q[0]), len(owners[0])
    assert len(set(post)) == len(post) and all(0 <= i < nW for i in post)
    assert len(set(map(tuple, owners))) == nW, 'duplicate worlds'
    holders = sorted({h for r in owners for h in r})
    # true posterior: uniform on posterior indices
    n = len(post)
    Ptrue = [F(0)] * nW
    for i in post: Ptrue[i] = F(1, n)
    true = [sum(Ptrue[i] * Q[i][a] for i in post) for a in range(nA)]
    vmax = max(true); opt = [a for a in range(nA) if true[a] == vmax]; bad = [a for a in range(nA) if true[a] < vmax]
    assert [str(v) for v in true] == rec['true_values_exact']
    assert opt == rec['optimal_actions'] and bad == rec['inferior_actions']
    Pm = marg(owners, Ptrue)
    # N27 baseline product choice (sanity): saved choice index is inferior
    c = {'file': fn, 'n_worlds': nW, 'n_posterior': n, 'holders': holders, 'n_cards': nC,
         'true_values': [str(v) for v in true], 'optimal': opt, 'inferior': bad,
         'N27_product_choice_index': wit['fit']['choice_index']}
    # ---- direction rule ----
    cand = [(min(Q[i][a] - Q[i][b] for b in bad), a, i) for a in opt for i in post]
    best = max(x[0] for x in cand)
    sel = min((x for x in cand if x[0] == best), key=lambda x: (x[1], x[2]))
    c['direction'] = {'margin': best, 'action': sel[1], 'world': sel[2]}
    assert best == rec['direction_pointwise_margin'] and sel[1] == rec['direction_action'] and sel[2] == rec['direction_world']
    # worlds anywhere in full support with strict pointwise margin (product repair exists in point-mass limit)
    full_strict = [i for i in range(nW) if any(min(Q[i][a] - Q[i][b] for b in bad) > 0 for a in opt)]
    c['full_support_worlds_with_strict_margin'] = len(full_strict)
    c['posterior_worlds_with_strict_margin'] = len([i for i in post if any(min(Q[i][a] - Q[i][b] for b in bad) > 0 for a in opt)])
    # ---- unary product grid ----
    theta = list(map(F, wit['fit']['theta']))
    assert len(theta) == 3 * nC
    def product_eval(th, a_dir, label):
        energy = [sum(th[3 * j + k] for j, k in enumerate(r)) for r in owners]
        s = max(energy)
        ex = [exp_bounds(e - s) for e in energy]
        zl = sum(x[0] for x in ex); zu = sum(x[1] for x in ex)
        res = {'beta': label}
        cons = []
        for b in bad:
            d = [r[a_dir] - r[b] for r in Q]
            nl = sum(v * x[0] if v >= 0 else v * x[1] for v, x in zip(d, ex))
            nu = sum(v * x[1] if v >= 0 else v * x[0] for v, x in zip(d, ex))
            lo, hi = ratio_iv(nl, nu, zl, zu)
            cons.append((b, lo, hi))
        res['contrasts'] = [(b, float(lo), float(hi)) for b, lo, hi in cons]
        res['certified_correct'] = all(lo > 0 for _, lo, _ in cons)
        res['certified_wrong_some'] = any(hi < 0 for _, _, hi in cons)
        # full product values (approx, midpoints) for reporting
        mid = [F(x[0] + x[1], 2) for x in ex]; Zm = sum(mid)
        res['values_mid'] = [float(sum(mid[i] * Q[i][a] for i in range(nW)) / Zm) for a in range(nA)]
        # marginal error interval
        elo = ehi = F(0)
        for j in range(nC):
            for h in holders:
                nl = sum(x[0] for r, x in zip(owners, ex) if r[j] == h); nu = sum(x[1] for r, x in zip(owners, ex) if r[j] == h)
                lo, hi = ratio_iv(nl, nu, zl, zu); t = Pm.get((j, h), F(0))
                lower = F(0) if lo <= t <= hi else min(abs(lo - t), abs(hi - t))
                elo = max(elo, lower); ehi = max(ehi, abs(lo - t), abs(hi - t))
        res['marg_err'] = (float(elo), float(ehi))
        # KL(P||p) = s + ln Z - mean_post energy - ln n  (float check only; ln not rigorous here)
        Zf = (zl + zu) / 2 / ONE
        res['KL_approx'] = float(s) + math.log(Zf) - float(sum(energy[i] for i in post) / n) - math.log(n)
        return res
    unary = []
    if best > 0:
        for beta in BETAS:
            th = theta[:]
            for j, k in enumerate(owners[sel[2]]): th[3 * j + k] += beta
            unary.append(product_eval(th, sel[1], str(beta)))
    else:
        # diagnostic only (not protocol): tilt toward tie-rule world anyway
        c['diagnostic_tiebreak_world_grid'] = []
        for beta in BETAS:
            th = theta[:]
            for j, k in enumerate(owners[sel[2]]): th[3 * j + k] += beta
            r = product_eval(th, sel[1], str(beta)); c['diagnostic_tiebreak_world_grid'].append(
                {'beta': r['beta'], 'certified_correct': r['certified_correct'], 'contrasts': r['contrasts']})
    c['unary'] = unary
    first_u = next((r['beta'] for r in unary if r['certified_correct']), None)
    c['first_unary_beta'] = first_u
    # compare with saved unary records
    assert len(unary) == len(rec['unary'])
    for mine, theirs in zip(unary, rec['unary']):
        assert mine['beta'] == theirs['beta'] and mine['certified_correct'] == theirs['correct_set_certified']
        for (b, lo, hi), t in zip(mine['contrasts'], theirs['contrasts']):
            assert b == t['other']
            tl, tu = float(F(t['lower'])), float(F(t['upper']))
            assert abs(lo - tl) < 1e-12 * max(1, abs(tl)) and abs(hi - tu) < 1e-12 * max(1, abs(tu)), (lo, tl, hi, tu)
        assert abs(mine['marg_err'][1] - float(F(theirs['marginal_error_upper']))) < 1e-12
        assert abs(mine['KL_approx'] - float(F(theirs['KL_upper']))) < 1e-9
    assert first_u == rec['first_unary_beta']
    # ---- joint mixtures (exact) ----
    q0 = list(map(F, wit['certificate']['q_exact']))
    assert len(q0) == nW and min(q0) >= 0 and sum(q0) == 1
    q0m = marg(owners, q0)
    mism_q0 = sum(1 for j in range(nC) for h in holders if q0m.get((j, h), 0) != Pm.get((j, h), 0))
    c['q0_marginal_mismatches'] = mism_q0
    vq0 = [sum(q0[i] * Q[i][a] for i in range(nW)) for a in range(nA)]
    c['q0_values'] = [str(v) for v in vq0]
    c['q0_argmax'] = [a for a in range(nA) if vq0[a] == max(vq0)]
    joint = []
    for lam, jr in zip(LAMS, rec['joint']):
        q = [(1 - lam) * x + lam * y for x, y in zip(q0, Ptrue)]
        assert min(q) >= 0 and sum(q) == 1
        qm = marg(owners, q)
        mism = sum(1 for j in range(nC) for h in holders if qm.get((j, h), 0) != Pm.get((j, h), 0))
        vals = [sum(q[i] * Q[i][a] for i in range(nW)) for a in range(nA)]
        correct = max(vals[a] for a in opt) > max(vals[b] for b in bad)
        argmax = [a for a in range(nA) if vals[a] == max(vals)]
        assert str(lam) == jr['lambda'] and [str(v) for v in vals] == jr['values_exact'] and correct == jr['correct_set_strict']
        joint.append({'lambda': str(lam), 'values': [str(v) for v in vals], 'values_float': [float(v) for v in vals],
                      'marginal_mismatches': mism, 'correct_strict': correct, 'argmax': argmax,
                      'unique_argmax': len(argmax) == 1, 'min_q_on_post': float(min(q[i] for i in post))})
    c['joint'] = joint
    first_j = next((j['lambda'] for j in joint if j['correct_strict']), None)
    assert first_j == rec['first_joint_lambda']
    c['first_joint_lambda'] = first_j
    # exact threshold lambda*: V(l) linear; correct iff max_opt V > max_bad V. Find inf of feasible l in [0,1].
    vP = true
    crit = set([F(0), F(1)])
    for a in range(nA):
        for b in range(nA):
            da = vq0[a] - vq0[b]; db = vP[a] - vP[b]
            # (1-l)da + l db = 0 -> l = da/(da-db)
            if da != db:
                l = F(da, 1) / (da - db)
                if 0 <= l <= 1: crit.add(l)
    crit = sorted(crit)
    def ok(l):
        v = [(1 - l) * x + l * y for x, y in zip(vq0, vP)]
        return max(v[a] for a in opt) > max(v[b] for b in bad)
    lstar = None
    for lo_, hi_ in zip(crit, crit[1:]):
        if ok((lo_ + hi_) / 2): lstar = lo_; break
    c['exact_inf_repair_lambda'] = str(lstar) if lstar is not None else None
    c['exact_inf_repair_lambda_float'] = float(lstar) if lstar is not None else None
    out['cases'].append(c)
    print(fn, 'opt', opt, 'bad', bad, 'true', [str(v) for v in true], 'dir', c['direction'],
          'first_u', first_u, 'first_j', first_j, 'lam*', c['exact_inf_repair_lambda'], flush=True)

(Path(sys.argv[2])).write_text(json.dumps(out, indent=1, default=str))
print('ALL ASSERTIONS PASSED')
