"""Auditor's own N14 recount (for R0) from saved arrays. Read-only. No RNG, no reference/prefix replay."""
import json, math
from pathlib import Path
import numpy as np

O = Path(r'C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\experiments\round12\N14\results')
STAGES = ('pilot', 'train', 'selection', 'safeguard', 'held', 'fixtures')
ARMS = ('hard', 'set', 'mse', 'direct'); EPOCHS = (5, 10, 25, 50); ALPHAS = (0., .25, .5, 1., 2., 4.)
data = {}; counts = {}
for s in STAGES:
    parts = []
    files = sorted((O/'data'/s).glob('*.npz'))
    for p in files:
        meta = json.loads(p.with_suffix('.json').read_text())
        with np.load(p) as a:
            d = {k: a[k] for k in a.files}
        assert meta['n'] == len(d['g']) and meta['first_g'] == int(d['g'][0])
        parts.append(d)
    data[s] = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]} if parts else {}
    counts[s] = len(data[s]['g'])
    assert np.array_equal(data[s]['g'], np.arange(counts[s]))
print('contexts per stage', counts, 'total', sum(counts.values()))
hands = {s: set(data[s]['original_hand'].tolist()) for s in ('train', 'selection', 'safeguard', 'held')}
print('pairwise hand overlap', {f'{a}-{b}': len(hands[a] & hands[b]) for i, a in enumerate(hands) for b in list(hands)[i+1:]})


def fwd(x, p):
    a = x
    for i in range(0, len(p), 2):
        a = a @ p[i] + p[i+1]
        if i + 2 < len(p):
            a = np.tanh(a)
    return a


def activation(d, z, nmin):
    ch = z.argmax(1) != d['base'].argmax(1)
    n = int(ch.sum()); h = len(set(d['original_hand'][ch].tolist())); seats = sorted(set((d['g'][ch] % 4).tolist()))
    mar = np.abs(z[:, 0] - z[:, 1])
    return dict(changed=n, hands=h, seats=seats, ok=(n >= nmin and h >= 8 and seats == [0, 1, 2, 3] and bool(np.all(mar[ch] >= 1e-6))))


def strat_ci(v, strata):
    v = np.asarray(v, float); n = len(v); m = math.fsum(v)/n; var = 0.
    for s in np.unique(strata):
        a = v[strata == s]; var += (len(a)/n)**2 * a.var(ddof=1)/len(a)
    h = 1.959963984540054*math.sqrt(var); return m, (m - h, m + h)

sel = data['selection']; qs = sel['q']*sel['hit'][:, None]; ix = np.arange(len(qs))
n_fits = 0; n_cand = 0; sel_mism = 0; models = {a: [] for a in ARMS}; fallback = 0
for arm in ARMS:
    for seed in range(5):
        f = O/'models'/f'{arm}_s{seed}'
        fr = json.loads((f/'frozen.json').read_text()); n_fits += 1
        trials = []
        for ep in EPOCHS:
            with np.load(f/f'candidate_{ep}.npz') as z:
                p = [z[f'p{i}'] for i in range(len(z.files))]
            out = fwd(sel['x'], p)
            saved = json.loads((f/f'trials_{ep}.json').read_text())
            assert [t['alpha'] for t in saved] == list(ALPHAS)
            for al, t in zip(ALPHAS, saved):
                pred = sel['base'] + al*out
                sc = float(qs[ix, pred.argmax(1)].mean()); act = activation(sel, pred, 32)['ok']
                if abs(sc - t['selection_score']) > 1e-12 or act != t['activation']['pass']:
                    sel_mism += 1
                trials.append((sc, ep, al, act)); n_cand += 1
        good = [t for t in trials if t[3]]
        if good:
            best = sorted(good, key=lambda t: (-t[0], t[1], t[2]))[0]
        else:
            fallback += 1; best = (None, 5, 0.)
        if (fr['selected_epoch'], fr['alpha']) != best[1:3] or fr['no_activated_candidate_fallback'] != (not good):
            sel_mism += 1
        with np.load(f/'selected.npz') as z:
            models[arm].append((fr['alpha'], [z[f'p{i}'] for i in range(len(z.files))]))
print('fits', n_fits, 'candidates', n_cand, 'selection mismatches', sel_mism, 'no-activation fallbacks', fallback)

def ens(d, arm):
    return d['base'] + sum(a*fwd(d['x'], p) for a, p in models[arm])/5

gates = json.loads((O/'gates.json').read_text())
g_ = data['safeguard']; qg = g_['q']*g_['hit'][:, None]; ig = np.arange(len(qg)); fx = data['fixtures']
passes = {}
for arm in ARMS:
    act = activation(fx, ens(fx, arm), 16)
    diff = qg[ig, ens(g_, arm).argmax(1)] - qg[ig, g_['base'].argmax(1)]
    m, ci = strat_ci(diff, g_['stratum'])
    passes[arm] = act['ok'] and ci[0] >= -.05
    print(f'{arm}: fixtures changed {act["changed"]}/768 hands {act["hands"]} seats {act["seats"]} act_ok {act["ok"]}; safeguard {m:.8f} [{ci[0]:.8f},{ci[1]:.8f}] n={len(diff)}; pass {passes[arm]} (saved {gates["arms"][arm]["pass"]})')
primary = passes['mse'] and passes['set']
print('primary pair pass', primary, 'saved', gates.get('primary_pair_pass'), 'game_arms saved', gates.get('game_arms'), 'games dir exists', (O/'games').exists())
h = data['held']; qh = h['q']*h['hit'][:, None]; ih = np.arange(len(qh)); base = qh[ih, h['base'].argmax(1)]
rep = json.loads((O/'held_report.json').read_text())
for arm in ARMS:
    v = qh[ih, ens(h, arm).argmax(1)]
    m, ci = strat_ci(v - base, h['stratum'])
    s = rep['arms'][arm]['score_minus_baseline']
    print(f'held {arm}: {m:.8f} [{ci[0]:.8f},{ci[1]:.8f}] n={len(v)} strata={len(np.unique(h["stratum"]))}  saved {s["mean"]:.8f} {s["ci95"]}')
