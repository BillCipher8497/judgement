"""External auditor's own reader for N25. Imports nothing from the project.
Rigorous enclosures: own integer fixed-point exp/ln with directed rounding
(Taylor + squaring for exp, atanh series for ln), exact Fractions elsewhere.
"""
import json, sys, math
from fractions import Fraction as F
from pathlib import Path
from collections import Counter
import numpy as np

R13 = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments\round13")
OUT = Path(sys.argv[1])
P = 400
ONE = 1 << P

def fl(x):  # floor(x*2^P) for Fraction
    x = F(x); return (x.numerator << P) // x.denominator
def ce(x):
    x = F(x); return -((-x.numerator << P) // x.denominator)

def exp_pos(y):
    """y>=0 Fraction -> (lo,hi) integers with lo/2^P <= exp(y) <= hi/2^P."""
    assert y >= 0
    k = 0
    while y / (1 << k) > F(1, 4096): k += 1
    r = y / (1 << k)
    rl, rh = fl(r), ce(r)
    lo = hi = ONE; tl = th = ONE
    for j in range(1, 60):
        tl = (tl * rl >> P) // j
        th = -((-(th * rh) >> P) // j)
        lo += tl; hi += th
    hi += 2  # tail: r^60/60! * 2 < 2^-700, far below one ulp
    for _ in range(k):
        lo = lo * lo >> P
        hi = -((-(hi * hi)) >> P)
    return lo, hi

def exp_neg(y):
    """exp(-y), y>=0."""
    lo, hi = exp_pos(y)
    return (ONE * ONE) // hi, -((-(ONE * ONE)) // lo)

def atanh_series(ul, uh, N=160):
    """0<=u<1/3: 2*atanh(u) bounds (fixed point)."""
    lo = hi = 0
    u2l = ul * ul >> P; u2h = -((-(uh * uh)) >> P)
    pl, ph = ul, uh
    for j in range(N):
        lo += pl // (2 * j + 1); hi += -((-ph) // (2 * j + 1))
        pl = pl * u2l >> P; ph = -((-(ph * u2h)) >> P)
    # tail <= u^(2N+1)/((2N+1)(1-u^2)) <= (1/3)^321*9/8 < 2^-500
    hi += 2
    return 2 * lo, 2 * hi

LN2 = atanh_series(fl(F(1, 3)), ce(F(1, 3)))

def ln_b(z):
    """z>0 Fraction -> (lo,hi) Fractions bounding ln z."""
    z = F(z); assert z > 0
    e = z.numerator.bit_length() - z.denominator.bit_length()
    m = z / F(2) ** e
    while m >= 2: m /= 2; e += 1
    while m < 1: m *= 2; e -= 1
    u = (m - 1) / (m + 1)
    al, ah = atanh_series(fl(u), ce(u))
    if e >= 0: l2l, l2h = e * LN2[0], e * LN2[1]
    else: l2l, l2h = e * LN2[1], e * LN2[0]
    return F(al + l2l, ONE), F(ah + l2h, ONE)

def selftest():
    import decimal  # only to sanity-compare my routines, not used in certificates
    for x in (F(0), F(1, 8), F(3), F(57, 2)):
        lo, hi = exp_neg(x)
        v = math.exp(-float(x)); assert lo / ONE <= v * (1 + 1e-12) and hi / ONE >= v * (1 - 1e-12) and hi - lo < 1 << 50
    for z in (F(1), F(2), F(1, 3), F(1680), F(7, 10 ** 12)):
        lo, hi = ln_b(z); v = math.log(z); assert lo <= v + 1e-12 and hi >= v - 1e-12 and hi - lo < F(1, 10 ** 100)
    # independent rational check: ln2 upper/lower vs 0.693147180559945309417232121458176568
    assert F(LN2[0], ONE) < F(693147180559945309417232121458176569, 10 ** 36) and F(LN2[1], ONE) > F(693147180559945309417232121458176568, 10 ** 36)
    # exp(1) vs e digits
    lo, hi = exp_pos(F(1)); E = F(2718281828459045235360287471352662497757, 10 ** 39)
    assert F(lo, ONE) < E + F(1, 10 ** 39) and F(hi, ONE) > E - F(1, 10 ** 39)

def ipf(owners, b, sweeps=20000):
    W, U = owners.shape
    w = np.ones(W)
    masks = [(owners[:, c] == k, float(b[(c, k)])) for c in range(U) for k in range(3)]
    for s in range(sweeps):
        for m, t in masks:
            cur = w[m].sum()
            if t == 0: w[m] = 0
            elif cur > 0: w[m] *= t / cur
        w /= w.sum()
        if s % 100 == 99 and max(abs(w[m].sum() - t) for m, t in masks) < 1e-13: break
    err = max(abs(w[owners[:, c] == k].sum() - float(b[(c, k)])) for c in range(U) for k in range(3))
    return w, err

def main():
    selftest()
    sel = json.loads((R13 / 'N22/results/selection.json').read_text())
    rows = []
    for tag, s in sel.items():
        for kid in s['indices']:
            with np.load(R13 / 'N22/results' / tag / f'{kid:07d}.npz', allow_pickle=False) as f:
                owners = f['owners'].astype(int); post = [int(i) for i in f['posterior']]; Q = f['Q'].astype(int)
            W, U = owners.shape; A = Q.shape[1]
            assert len(set(post)) == len(post) and all(0 <= i < W for i in post)
            assert len({tuple(r) for r in owners}) == W
            n = len(post)
            truth = [F(sum(Q[i, a] for i in post), n) for a in range(A)]
            best = max(truth); inferior = [a for a in range(A) if truth[a] < best]
            n24 = json.loads((R13 / 'N24/results' / tag / f'{kid:07d}_default.json').read_text())
            rec = json.loads((R13 / 'N25/results' / tag / f'{kid:07d}.json').read_text())
            assert [F(x) for x in n24['true_values_exact']] == truth
            assert [F(x) for x in rec['true_values_exact']] == truth
            c = int(n24['choice_index']); assert rec['selected_action'] == c
            row = dict(tag=tag, key=kid, W=W, reach=n, truth=[str(t) for t in truth], relevant=bool(inferior),
                       chosen=c, chosen_truly_optimal=truth[c] == best,
                       n24_flags=dict(opt_success=n24['optimizer_success'], marg_pass=n24['marginal_threshold_pass'],
                                      unambiguous=n24['action_unambiguous']))
            # exact feasibility of saved q
            q = [F(x) for x in rec['q_exact']]; assert len(q) == W
            b = {}
            for cc in range(U):
                cnt = Counter(owners[i, cc] for i in post)
                for k in range(3): b[(cc, k)] = F(cnt.get(k, 0), n)
            feas = min(q) >= 0 and sum(q) == 1
            for cc in range(U):
                for k in range(3):
                    feas &= sum((q[w] for w in range(W) if owners[w, cc] == k), F(0)) == b[(cc, k)]
            Pv = [F(0)] * W
            for i in post: Pv[i] = F(1, n)
            row['q_feasible_exact'] = bool(feas)
            row['q_equals_P'] = q == Pv
            row['fallback_P'] = rec['attempts'][-1]['alpha_exact'] == '1'
            row['attempts'] = [(a['alpha_exact'], a['accepted'], a['minimum_q_exact'][:30]) for a in rec['attempts']]
            row['q_support'] = sum(1 for x in q if x > 0)
            # theta and energies
            theta = [F(x) for x in n24['theta']]; assert len(theta) == 3 * U
            en = [sum((theta[3 * cc + owners[w, cc]] for cc in range(U)), F(0)) for w in range(W)]
            shift = max(en)
            target = sum((en[i] for i in post), F(0)) / n
            # check theta.b equals E_P[energy]
            assert target == sum((theta[3 * cc + k] * b[(cc, k)] for cc in range(U) for k in range(3)), F(0))
            ex = [exp_neg(shift - e) for e in en]
            zl = F(sum(x[0] for x in ex), ONE); zh = F(sum(x[1] for x in ex), ONE)
            lzl = ln_b(zl)[0]; lzh = ln_b(zh)[1]
            hl = hh = 0  # fixed point sums of -q ln q
            for x in q:
                if x:
                    l, u = ln_b(x)
                    hl += fl(-x * u); hh += ce(-x * l)
            Hl, Hh = F(hl, ONE), F(hh, ONE)
            Gu = shift + lzh - target - Hl
            Gl = shift + lzl - target - Hh
            row['G_lower'] = float(Gl); row['G_upper'] = float(Gu)
            row['G_upper_exact_vs_saved'] = (F(rec['entropy_gap_lower_exact']) <= Gu + F(1, 10 ** 90)) and (Gl - F(1, 10 ** 90) <= F(rec['entropy_gap_upper_exact']))
            row['G_saved_upper'] = float(F(rec['entropy_gap_upper_exact']))
            assert Gu >= 0
            comps = []
            for i in inferior:
                d = [int(Q[w, c]) - int(Q[w, i]) for w in range(W)]
                nl = sum(dd * (x[0] if dd >= 0 else x[1]) for dd, x in zip(d, ex))
                nh = sum(dd * (x[1] if dd >= 0 else x[0]) for dd, x in zip(d, ex))
                rat = [F(nn, ONE) / z for nn in (nl, nh) for z in (zl, zh)]
                L, Uu = min(rat), max(rat)
                rng = max(d) - min(d)
                cert = L > 0 and 2 * L * L > rng * rng * Gu
                err = rng * math.sqrt(float(Gu) / 2)
                savedcmp = [x for x in rec['comparisons'] if x['inferior_action_index'] == i][0]
                comps.append(dict(i=i, true_gap=float(best - truth[i]), range=rng, L=float(L), U=float(Uu),
                                  pinsker_err=err, slack=float(L) - err, ratio=err / float(L) if L > 0 else None,
                                  certified=cert, saved_cert=savedcmp['certified'],
                                  saved_L=float(F(savedcmp['contrast_lower_exact'])),
                                  overlap=F(savedcmp['contrast_lower_exact']) <= Uu and Ll_ok(L, savedcmp)))
            row['comparisons'] = comps
            row['certified'] = bool(inferior) and all(x['certified'] for x in comps)
            # non-certificate sanity: float IPF max-entropy p*
            w_, err_ = ipf(owners, b, sweeps=3000)
            vals = Q.T.astype(float) @ w_
            row['ipf_marg_err'] = err_
            row['ipf_values'] = vals.tolist()
            row['ipf_argmax_set_truly_optimal'] = all(truth[a] == best for a in range(A) if vals[a] >= vals.max() - 1e-9)
            row['ipf_vs_Qtheta_TV'] = None
            rows.append(row)
            print(tag, kid, 'rel' if inferior else 'ind', 'feas', feas, 'fb', row['fallback_P'], 'Gu %.3e' % float(Gu),
                  [('%.4g' % x['L'], '%.3g' % x['ratio'] if x['ratio'] else None, x['certified']) for x in comps], flush=True)
            OUT.write_text(json.dumps(rows, indent=1, default=str))

def Ll_ok(L, saved):
    return F(saved['contrast_upper_exact']) >= L

if __name__ == '__main__':
    main()
