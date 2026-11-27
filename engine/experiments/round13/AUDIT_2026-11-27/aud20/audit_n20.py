"""Independent N20 audit reader: exact Fraction rebuild of every endpoint LP."""
import json, sys, itertools
from fractions import Fraction as Fr
from pathlib import Path
import numpy as np
EXP = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments")
N9 = EXP/'round12/N9/results'; N12 = EXP/'round12/N12/results'
N19 = EXP/'round13/N19/results'; N20 = EXP/'round13/N20/results'
TAGS = ('S2R4n2_t0','S2R4n2_t-1','S3R4n3_t0','S3R4n3_t-1')
fail = {k:0 for k in ['primal','dual','gap','value_vs_n19','value_vs_n20field','n19vertex','align','d_sign','sense','files']}
tot = dict(ctx=0, ep=0, strict=0, tie=0, wrong=0, whole=0)
per = {}
align_detail = {}
def contexts(d):
    for j in range(len(d['ids'])):
        a,b = map(int, d['card_offset'][j:j+2]); f,k = map(int, d['owner_offset'][j:j+2]); r,s = map(int, d['reach_offset'][j:j+2])
        U = b-a
        yield int(d['ids'][j]), d['owners'][f:k].reshape(-1,U).astype(int), d['posterior'][r:s].astype(int), int(d['count'][j])
for tag in TAGS:
    with np.load(N9/tag/'data.npz') as z: d = {k: z[k] for k in ('ids','card_offset','owner_offset','reach_offset','owners','posterior','count')}
    ctx = {kid:(Fm,post,cnt) for kid,Fm,post,cnt in contexts(d)}
    n19 = json.loads((N19/tag/'contexts.json').read_text())
    n19keys = [c['key_id'] for c in n19]
    n20files = sorted(p.name for p in (N20/tag).glob('*_m*.json'))
    expect = sorted(f'{k:07d}_{e}.json' for k in n19keys for e in ('min','max'))
    if n20files != expect: fail['files'] += 1; print('FILES MISMATCH', tag)
    n20ctx = {c['key_id']: c for c in json.loads((N20/tag/'contexts.json').read_text())}
    if sorted(n20ctx) != sorted(n19keys): fail['files'] += 1
    st = dict(ctx=0, strict=0, tie=0, wrong=0, whole=0, reach=0, tiecost=Fr(0))
    for c in n19:
        kid = c['key_id']; Fm, post, cnt = ctx[kid]
        W, U = Fm.shape
        with np.load(N12/tag/f'{kid:07d}.npz') as z: Q = z['Q'].astype(int); P12 = z['posterior'].astype(int); H = z['hands'].astype(int)
        assert len(set(post.tolist())) == cnt == len(post)
        if len(Q) != W or not np.array_equal(P12, post): fail['align'] += 1
        # alignment: each world's opponent partition from N12 hands equals F's partition
        ok_align = False
        for h in [p for p in range(4) if all(sorted(H[w,p]) == sorted(H[0,p]) for w in range(W))]:
            opps = [(h+k)%4 for k in (1,2,3)]
            pool = sorted({int(x) for w in range(W) for p in opps for x in H[w,p]})
            for cards in itertools.combinations(pool, U):
                for perm in itertools.permutations(opps):
                    if all(all(cards[u] in H[w,perm[Fm[w,u]]].tolist() for u in range(U)) for w in range(W)):
                        ok_align = True; align_detail[(h,perm==tuple(opps))] = align_detail.get((h,perm==tuple(opps)),0)+1; break
                if ok_align: break
            if ok_align: break
        if not ok_align: fail['align'] += 1
        if len({tuple(r) for r in Fm.tolist()}) != W: fail['align'] += 1
        dvec = [int(Q[w,1]) - int(Q[w,0]) for w in range(W)]
        true = sum((Fr(dvec[i], cnt) for i in post), Fr(0))
        if true == 0 or (1 if true > 0 else 0) != c['true_better_action_index']: fail['d_sign'] += 1
        # rebuild A, b
        A = [[1]*W]; b = [Fr(1)]
        for u in range(U):
            for o in range(3):
                row = [int(Fm[w,u]==o) for w in range(W)]
                A.append(row); b.append(Fr(sum(row[i] for i in post), cnt))
        vals = {}
        for e, sgn in (('min',1),('max',-1)):
            cert = json.loads((N20/tag/f'{kid:07d}_{e}.json').read_text())
            tot['ep'] += 1
            if cert.get('sense') != sgn or cert.get('key_id') != kid: fail['sense'] += 1
            x = [Fr(0)]*W
            for i,v in cert['primal'].items(): x[int(i)] = Fr(v)
            y = [Fr(v) for v in cert['dual']]
            cost = [sgn*v for v in dvec]
            if len(y) != len(A) or any(v < 0 for v in x) or any(sum((a*xi for a,xi in zip(row,x)),Fr(0)) != bi for row,bi in zip(A,b)):
                fail['primal'] += 1
            # dual feasibility over EVERY world: A^T y <= c
            if any(sum((A[r][w]*y[r] for r in range(len(A))),Fr(0)) > cost[w] for w in range(W)): fail['dual'] += 1
            pv = sum((cw*xw for cw,xw in zip(cost,x)),Fr(0)); dv = sum((bi*yi for bi,yi in zip(b,y)),Fr(0))
            if pv != dv: fail['gap'] += 1
            val = sgn*pv; vals[e] = val
            if val != Fr(c['endpoints'][e]['exact_value']): fail['value_vs_n19'] += 1
            if val != Fr(cert['exact_value']): fail['value_vs_n20field'] += 1
            # also re-check N19's own saved vertex feasibility/value
            xs = [Fr(0)]*W
            for i,v in c['endpoints'][e]['support'].items(): xs[int(i)] = Fr(v)
            if any(v<0 for v in xs) or any(sum((a*xi for a,xi in zip(row,xs)),Fr(0)) != bi for row,bi in zip(A,b)) or sum((dv_*xv for dv_,xv in zip(dvec,xs)),Fr(0)) != val:
                fail['n19vertex'] += 1
        lo, hi = vals['min'], vals['max']
        strict = lo > 0 if true > 0 else hi < 0
        tie = lo <= 0 <= hi
        wrong = lo < 0 if true > 0 else hi > 0
        st['ctx'] += 1; st['strict'] += strict; st['tie'] += tie; st['wrong'] += wrong; st['whole'] += (lo == hi); st['reach'] += cnt
        if tie: st['tiecost'] += abs(true)*cnt
        r20 = n20ctx[kid]
        if (r20['strictly_identified'], r20['tie_reachable'], r20['wrong_preference_reachable'], r20['entire_advantage_value_identified']) != (strict, tie, wrong, lo==hi): fail['value_vs_n20field'] += 1
        if c['identified_by_marginals'] != strict: fail['value_vs_n19'] += 1
    st['tiecost'] = str(st['tiecost']/st['reach'])
    per[tag] = st
    for k in ('ctx','strict','tie','wrong','whole'): tot[k] += st[k]
print(json.dumps(per, indent=1)); print('totals', tot); print('failures', fail); print('align (hero, canonical opp order) counts', align_detail)
