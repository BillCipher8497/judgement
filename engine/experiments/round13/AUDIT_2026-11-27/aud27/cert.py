"""Independent N27 value/certificate audit.
Own readers over saved npz/json; own big-integer fixed-point exp/ln enclosures (no Decimal, no project code).
"""
import json, sys, math, hashlib
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations
import numpy as np

ROOT = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments")
N27 = ROOT / "round13/N27/results"
TAGS = ["S3R4n3_t0", "S3R4n3_t-1"]
STAGES = ["screen", "confirmation"]
R = 4
P = 640              # fixed-point bits
MARG = 1 << 16       # outward margin in ulps for ln (covers accumulated floor errors)
ONE = 1 << P

# ---------- rigorous fixed-point primitives ----------
def atanh_fp(y):
    """sum y^(2j+1)/(2j+1) for 0<=y<=1/3*ONE, floor arithmetic; returns approx (error << MARG ulps)."""
    y2 = y * y >> P; term = y; s = 0; j = 0
    while term:
        s += term // (2 * j + 1); term = term * y2 >> P; j += 1
    return s

LN2 = 2 * atanh_fp(ONE // 3)  # ln2 = 2 atanh(1/3)
LN2_LO, LN2_HI = LN2 - MARG, LN2 + MARG

def ln_bounds_int(V):
    """bounds (lo,hi) in ulps of ln(V/2^P) for integer V>0."""
    k = V.bit_length() - 1 - P
    M = (V << P) >> (P + k) if k >= 0 else V << (-k)   # m*2^P, m in [1,2); floor when k>0
    exact = (k <= 0) or (V & ((1 << k) - 1) == 0)
    y = ((M - ONE) << P) // (M + ONE)
    a = 2 * atanh_fp(y)
    lo = a - 4 * MARG + (k * LN2_LO if k >= 0 else k * LN2_HI)
    hi = a + 4 * MARG + (k * LN2_HI if k >= 0 else k * LN2_LO)
    if not exact: hi += 4 * MARG  # floor of M lowers it by < 1ulp*2^-P relative; covered generously
    return lo, hi

def ln_up_frac(x):  # upper bound on ln(x), x Fraction > 0
    V = -((-x.numerator << P) // x.denominator)  # ceil(x*2^P)
    return F(ln_bounds_int(V)[1], ONE)

def ln_lo_frac(x):
    V = (x.numerator << P) // x.denominator      # floor
    assert V > 0
    return F(ln_bounds_int(V)[0], ONE)

def exp_bounds(t):
    """integer bounds [L,U] on exp(t)*2^P for Fraction t."""
    s = max(0, math.ceil(math.log2(abs(float(t)) + 1e-300)) + 10) if t != 0 else 0
    y = t / (1 << s); N = 40
    S = F(0); term = F(1)
    for n in range(N + 1):
        S += term; term = term * y / (n + 1)
    rem = 2 * abs(term)  # |y|<2^-9: tail <= 2*|first omitted term|
    L = ((S - rem).numerator << P) // (S - rem).denominator
    U = -((-(S + rem).numerator << P) // (S + rem).denominator)
    for _ in range(s):
        L = L * L >> P; U = -((-U * U) >> P)
    return max(L, 0), U

# ---------- audit ----------
def decode(raw):
    raw = bytes(raw).ljust(20, b"\0"); seat, L = raw[0], raw[1]
    mask = int.from_bytes(raw[2:4], "little")
    return seat, tuple(c for c in range(12) if mask >> c & 1), tuple(raw[4:4 + L])

corpora = {tag: np.load(ROOT / "round12/N2/results" / tag / "posterior_supports.npz") for tag in TAGS}
sel = json.loads((N27 / "selection.json").read_text())
out = {"contexts": []}
agg = {}
tot_entries = 0
for stage in STAGES:
    for tag in TAGS:
        z = corpora[tag]
        cnt = dict(contexts=0, relevant=0, indifferent=0, safe=0, bad=0, uncert=0, numwrong=0, solver_fail=0, moment_flags=0, ambig_rel=0)
        for kid in sel[stage][tag]["indices"]:
            t = np.load(N27 / stage / tag / f"{kid:07d}.npz")
            f = json.loads((N27 / stage / tag / f"{kid:07d}_fit.json").read_text())
            c = json.loads((N27 / stage / tag / f"{kid:07d}_certificate.json").read_text())
            Q = t["Q"].astype(int); owners = t["owners"].astype(int); post = t["posterior"].astype(int)
            hands = t["hands"]; hero = int(t["hero"]); W, A = Q.shape; tot_entries += W * A
            # --- structure checks against the N2 corpus key ---
            seat, hand, hist = decode(z["keys"][kid])
            assert seat == hero and tuple(t["hand"]) == hand and tuple(t["history"]) == hist
            plays = list(hist[4:]); assert len(plays) == hero and len(hand) == 3
            if plays:
                fol = [x for x in hand if x // R == plays[0] // R]; legal = sorted(fol or hand)
            else: legal = sorted(hand)
            assert sorted(map(int, t["actions"])) == legal and list(map(int, t["actions"])) == legal
            unseen = sorted(set(range(12)) - set(hand) - set(plays)); assert list(t["unseen"]) == unseen
            opps = [(hero + j) % 4 for j in (1, 2, 3)]
            # sizes: opponent holds 3 - (#plays already made by that seat) unseen cards
            need = [3 - (1 if p < hero else 0) for p in opps]
            rows = set()
            for i in range(W):
                h = hands[i]
                assert sorted(map(int, h[hero])) == list(hand)
                for p in range(4):
                    if p < hero: assert plays[p] in set(map(int, h[p]))
                o = tuple(int(x) for x in owners[i]); rows.add(o)
                for ci, card in enumerate(unseen): assert card in set(map(int, h[opps[o[ci]]]))
                assert [o.count(j) for j in range(3)] == need
            # enumerate all structural assignments independently: hand sizes + first-trick revealed voids
            voidseat = {p for p in range(1, hero) if plays[p] // R != plays[0] // R}
            led = plays[0] // R if plays else None
            from itertools import product as _prod
            nstruct = 0; allrows = set()
            for o in _prod(range(3), repeat=len(unseen)):
                if [o.count(j) for j in range(3)] != need: continue
                if any(opps[o[ci]] in voidseat and card // R == led for ci, card in enumerate(unseen)): continue
                allrows.add(o)
            assert rows == allrows, (len(rows), len(allrows))
            nmult = len(allrows); assert len(rows) == W == nmult
            # posterior vs N2 frozen corpus
            assert len(post) == len(set(post.tolist())) == int(z["reach_count"][kid]) and post.min() >= 0 and post.max() < W
            hc = z["holder_counts"][kid]
            for ci, card in enumerate(unseen):
                for j in range(3): assert int((owners[post, ci] == j).sum()) == int(hc[card][j])
            # payoffs are hit-or-zero
            hit = 10 + hist[hero]; assert int(t["hit"]) == hit and set(np.unique(Q).tolist()) <= {0, hit}
            # --- exact true values ---
            n = len(post)
            truth = [F(int(Q[post, a].sum()), n) for a in range(A)]
            assert list(map(str, truth)) == c["true_values_exact"]
            best = max(truth); relevant = min(truth) < best
            assert relevant == c["decision_relevant"]
            # --- numerical forward of the saved theta (high precision) ---
            theta = [F(x) for x in f["theta"]]; assert len(theta) == 3 * owners.shape[1]
            ex = [exp_bounds(th) for th in theta]
            eL, eU = [], []
            for i in range(W):
                l = u = ONE
                for ci in range(owners.shape[1]):
                    a_, b_ = ex[3 * ci + owners[i, ci]]; l = l * a_ >> P; u = -((-u * b_) >> P)
                eL.append(l); eU.append(u)
            zl, zu = sum(eL), sum(eU)
            vals = [float(sum(F(l + u, 2) * int(Q[i, a]) for i, (l, u) in enumerate(zip(eL, eU))) / F(zl + zu, 2)) for a in range(A)]
            choice = next(a for a, v in enumerate(vals) if v >= max(vals) - 1e-10)
            sv = sorted(vals); margin_dec = abs(sv[-1] - sv[-2] - 1e-10)
            assert choice == f["choice_index"] == c["selected_action"], (stage, tag, kid, vals, f["predicted_values"])
            numreg = best - truth[choice]; assert numreg == F(c["numeric_true_regret_exact"])
            rec = dict(stage=stage, tag=tag, kid=kid, W=W, A=A, n=n, truth=list(map(str, truth)), choice=choice, numeric_regret=str(numreg), decoder_margin=margin_dec)
            cnt["contexts"] += 1; cnt["solver_fail"] += not f["optimizer_success"]; cnt["moment_flags"] += f["moment_residual_numeric"] > 1e-8
            if not relevant:
                cnt["indifferent"] += 1; assert c["classification"] == "indifferent"; rec["cls"] = "indifferent"; out["contexts"].append(rec); continue
            cnt["relevant"] += 1; cnt["numwrong"] += numreg > 0; cnt["ambig_rel"] += bool(f["ambiguous"])
            # --- exact feasibility of q ---
            q = [F(x) for x in (c["q_exact"] if isinstance(c["q_exact"], list) else __import__("ast").literal_eval(c["q_exact"]))]
            assert len(q) == W and min(q) >= 0 and sum(q) == 1
            U = owners.shape[1]
            b = {}
            for ci in range(U):
                for j in range(3):
                    b[ci, j] = F(int((owners[post, ci] == j).sum()), n)
                    assert sum((q[i] for i in range(W) if owners[i, ci] == j), F(0)) == b[ci, j]
            target = sum((theta[3 * ci + j] * b[ci, j] for ci in range(U) for j in range(3)), F(0))
            # sanity: sum q*E == target exactly
            E = [sum((theta[3 * ci + owners[i, ci]] for ci in range(U)), F(0)) for i in range(W)]
            assert sum((qq * e for qq, e in zip(q, E) if qq), F(0)) == target
            # H(q) lower bound: -sum q ln q  >= -sum q * lnup(q)
            cache = {}
            Hl = F(0)
            for qq in q:
                if qq:
                    if qq not in cache: cache[qq] = ln_up_frac(qq)
                    Hl -= qq * cache[qq]
            lnZu = ln_up_frac(F(zu, ONE))
            gap_u = lnZu - target - Hl
            assert gap_u >= 0
            correct = numreg == 0
            others = [a for a in range(A) if (truth[a] < best if correct else truth[a] == best)]
            comps = []; allpass = True
            for o in others:
                d = [int(Q[i, choice]) - int(Q[i, o]) for i in range(W)]
                nl = sum(di * (eL[i] if di >= 0 else eU[i]) for i, di in enumerate(d))
                nu = sum(di * (eU[i] if di >= 0 else eL[i]) for i, di in enumerate(d))
                rat = [F(x, y) for x in (nl, nu) for y in (zl, zu)]
                lo, hi = min(rat), max(rat); width = max(d) - min(d)
                ok = lo > 0 and 2 * lo * lo > width * width * gap_u
                slack = float(lo) - width * math.sqrt(float(gap_u) / 2)
                comps.append(dict(other=o, lo=float(lo), width=width, slack=slack, ok=ok))
                allpass &= ok
                # cross-check against saved (saved interval must overlap ours)
                sv_ = next(s for s in c["comparisons"] if s["other_action"] == o) if isinstance(c["comparisons"], list) else None
                if sv_ is not None:
                    assert F(sv_["range_exact"]) == width and abs(float(F(sv_["lower_exact"])) - float(lo)) < 1e-30 + 1e-12 * abs(float(lo))
            if isinstance(c["comparisons"], list): assert len(c["comparisons"]) == len(others)
            cls = ("certified safe" if correct else "certified inferior ideal preference") if allpass else "uncertified"
            assert cls == c["classification"], (stage, tag, kid, cls, c["classification"])
            cnt["safe"] += cls == "certified safe"; cnt["bad"] += cls == "certified inferior ideal preference"; cnt["uncert"] += cls == "uncertified"
            rec.update(cls=cls, gap_upper=float(gap_u), saved_gap_upper=float(F(c["entropy_gap_upper_exact"])), comps=comps, min_slack=min(x["slack"] for x in comps))
            if cls == "certified inferior ideal preference":
                lb = min(best - v for v in truth if v < best); assert F(c["ideal_regret_lower_bound_exact"]) == lb
                rec["ideal_regret_lower_bound"] = str(lb)
                # full pairwise certified ordering at p*
                pairs = {}
                for a1, a2 in combinations(range(A), 2):
                    d = [int(Q[i, a1]) - int(Q[i, a2]) for i in range(W)]
                    nl = sum(di * (eL[i] if di >= 0 else eU[i]) for i, di in enumerate(d)); nu = sum(di * (eU[i] if di >= 0 else eL[i]) for i, di in enumerate(d))
                    rat = [F(x, y) for x in (nl, nu) for y in (zl, zu)]; lo, hi = min(rat), max(rat); width = max(d) - min(d)
                    rad = width * math.sqrt(float(gap_u) / 2)
                    pairs[f"{a1}-{a2}"] = [float(lo) - rad, float(hi) + rad]
                rec["pstar_pairwise_diff_enclosure"] = pairs
            out["contexts"].append(rec)
        agg[f"{stage}/{tag}"] = cnt
        print(stage, tag, cnt, flush=True)
out["agg"] = agg; out["entries"] = tot_entries
tot = {k: sum(v[k] for v in agg.values()) for k in next(iter(agg.values()))}
out["total"] = tot
print("TOTAL", tot, "Q entries", tot_entries)
rel = [r for r in out["contexts"] if r["cls"] != "indifferent"]
print("min certificate slack over all 103 relevant:", min(r["min_slack"] for r in rel))
print("max gap upper:", max(r["gap_upper"] for r in rel), " min decoder margin (all 256):", min(r["decoder_margin"] for r in out["contexts"]))
for r in rel:
    if r["cls"] != "certified safe" or r["numeric_regret"] != "0":
        print(json.dumps({k: r[k] for k in ("stage", "tag", "kid", "W", "n", "truth", "choice", "numeric_regret", "cls", "gap_upper", "saved_gap_upper", "comps", "ideal_regret_lower_bound", "pstar_pairwise_diff_enclosure") if k in r}))
Path("cert_out.json").write_text(json.dumps(out, indent=1))
