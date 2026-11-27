"""Auditor's independent replay of the N21 frozen-model screen from saved held logits (no refit)."""
import json, math
from fractions import Fraction as F
from pathlib import Path
import numpy as np

EXP = Path(r'C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments')
OUT = Path(__file__).parent
radii = json.loads((OUT/'a_n21_radii.json').read_text())  # auditor's own radii
TAGS = ('S2R4n2_t0', 'S2R4n2_t-1', 'S3R4n3_t0', 'S3R4n3_t-1')
CONFIGS = ('summary_linear', 'summary_mlp', 'rich_mlp'); LOSSES = ('marginal', 'joint')
T975_4 = 2.7764451051977987
fits = []; mism = 0; ndec = 0; held_split_check = []
for tag in TAGS:
    with np.load(EXP/'round12/N9/results'/tag/'data.npz') as d:
        d = {k: d[k] for k in ('ids', 'card_offset', 'owner_offset', 'reach_offset', 'owners', 'posterior', 'count', 'split', 'target')}
    info = {}
    held_order = []
    for j, kid in enumerate(d['ids']):
        a, b = int(d['card_offset'][j]), int(d['card_offset'][j+1]); U = b - a
        f0, f1 = int(d['owner_offset'][j]), int(d['owner_offset'][j+1]); r0, r1 = int(d['reach_offset'][j]), int(d['reach_offset'][j+1])
        info[int(kid)] = dict(U=U, F=d['owners'][f0:f1].reshape(-1, U).astype(int), post=d['posterior'][r0:r1].astype(int),
                              count=int(d['count'][j]), split=int(d['split'][j]))
        if int(d['split'][j]) == 2:
            held_order.append(int(kid))
    off = {}; acc = 0
    for kid in held_order:
        off[kid] = acc; acc += info[kid]['U']
    rad = {r['key']: r for r in radii[tag]}
    assert all(info[k]['split'] == 2 for k in rad)
    Qs = {}
    for kid in rad:
        with np.load(EXP/'round12/N12/results'/tag/f'{kid:07d}.npz') as q:
            Qs[kid] = q['Q'].astype(np.int64)
    for cfg in CONFIGS:
        for loss in LOSSES:
            for seed in range(5):
                for budget in (20, 80):
                    with np.load(EXP/'round12/N9/results'/tag/'models'/f'{cfg}_{loss}_s{seed}'/f'held_{budget}.npz') as h:
                        logits = h['logits']; key_ids = h['key_ids'].tolist()
                    assert key_ids == held_order and len(logits) == acc
                    saved = json.loads((EXP/'round13/N21/results/screen'/tag/f'{cfg}_{loss}_s{seed}_b{budget}.json').read_text())
                    srec = {r['key_id']: r for r in saved['records']}
                    pos = wrong = poswrong = 0
                    for kid, R in rad.items():
                        I = info[kid]; U = I['U']; z = logits[off[kid]:off[kid]+U]
                        e = np.array([sum(z[c, I['F'][w, c]] for c in range(U)) for w in range(len(I['F']))])
                        p = np.exp(e - e.max()); p /= p.sum()
                        marg = np.zeros((U, 3))
                        for w in range(len(p)):
                            marg[np.arange(U), I['F'][w]] += p[w]
                        tgt = np.zeros((U, 3))
                        for w in I['post']:
                            tgt[np.arange(U), I['F'][w]] += 1
                        tgt /= I['count']
                        err = float(np.abs(marg - tgt).max())
                        Q = Qs[kid]; means = p @ Q
                        choice = 0 if means[0] >= means.max() - 1e-10 else 1
                        truth = Q[I['post']].sum(0); deficit = int(truth.max() - truth[choice])
                        calib = R['kind'] == 'infinite' or err < float(F(R['radius'])) - 1e-10
                        clear = abs(float(means[1] - means[0])) > 1e-10
                        scr = calib and clear
                        s = srec[kid]
                        if not (s['screen_positive'] == scr and s['choice'] == choice and s['actual_integer_deficit'] == deficit
                                and abs(s['max_holder_marginal_error'] - err) < 1e-9):
                            mism += 1
                        pos += scr; wrong += deficit > 0; poswrong += scr and deficit > 0; ndec += 1
                    fits.append(dict(tag=tag, cfg=cfg, loss=loss, seed=seed, budget=budget, n=len(rad), pos=pos, wrong=wrong, poswrong=poswrong,
                                     saved_pos=saved['n_screen_positive'], saved_wrong=saved['n_actual_wrong']))
print('recipes', len(fits), 'decisions', ndec, 'per-decision mismatches', mism)
print('screen positives', sum(f['pos'] for f in fits), 'positives with deficit', sum(f['poswrong'] for f in fits), 'actual wrong', sum(f['wrong'] for f in fits))
print('fit-level count mismatches', sum(f['pos'] != f['saved_pos'] or f['wrong'] != f['saved_wrong'] for f in fits))
summ = json.loads((EXP/'round13/N21/results/screen_summary.json').read_text())
worst = 0
for tag in TAGS:
    for cfg in CONFIGS:
        for budget in (20, 80):
            vals = []
            for s in range(5):
                fj = next(f for f in fits if (f['tag'], f['cfg'], f['loss'], f['seed'], f['budget']) == (tag, cfg, 'joint', s, budget))
                fm = next(f for f in fits if (f['tag'], f['cfg'], f['loss'], f['seed'], f['budget']) == (tag, cfg, 'marginal', s, budget))
                vals.append(F(fj['pos'], fj['n']) - F(fm['pos'], fm['n']))
            m = sum(vals)/5
            sd = math.sqrt(float(sum((v - m)**2 for v in vals)/4))
            half = T975_4*sd/math.sqrt(5)
            c = summ['coverage_contrasts'][f'{tag}/{cfg}/{budget}']
            worst = max(worst, abs(float(m) - c['mean']), abs(float(m) - half - c['ci95'][0]), abs(float(m) + half - c['ci95'][1]))
            print(f'{tag}/{cfg}/{budget}', f'{float(m):.8f} [{float(m)-half:.8f}, {float(m)+half:.8f}]', c['scope'])
print('max CI discrepancy', worst, 'n contrasts', len(summ['coverage_contrasts']))
