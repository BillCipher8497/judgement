"""Descriptive screen of frozen models; no refitting, tuning or new draws."""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

TASK = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK.parent / 'N20'))
import study as S
np = S.B.np
BUFFER = 1e-10


def main():
    assert json.loads((TASK / 'results/verification.json').read_text())['n_contexts'] == 224
    input_paths = [TASK / 'results/verification.json']
    for tag in S.TAGS:
        input_paths += [TASK / 'results' / tag / 'contexts.json',
                        S.ROUND12 / 'N9/results' / tag / 'data.npz']
        for cfg in S.B.CONFIGS:
            for loss in S.B.LOSSES:
                for seed in range(5):
                    for budget in (20, 80):
                        input_paths += [S.ROUND12 / 'N9/results' / tag / 'models' /
                                        f'{cfg}_{loss}_s{seed}' / f'held_{budget}.npz',
                                        S.ROUND12 / 'N12/results' / tag /
                                        f'{cfg}_{loss}_s{seed}_b{budget}.json']
    binding = {'sources': {str(TASK / name): S.sha(TASK / name)
                            for name in ('screen.py', 'verify_screen.py')},
               'inputs': {str(p): S.sha(p) for p in input_paths}}
    freeze_path = TASK / 'results/screen_freeze.json'
    if freeze_path.exists():
        assert json.loads(freeze_path.read_text()) == binding
    else:
        S.save(freeze_path, binding)
    fits = []
    paths = []
    for tag, rows, old in S.conditions():
        selected = {a['key_id']: a for a in json.loads(
            (TASK / 'results' / tag / 'contexts.json').read_text())}
        held = [r for r in rows.values() if r.split == 2]
        positions = {r.kid: j for j, r in enumerate(held)}
        offsets = np.r_[0, np.cumsum([len(r.x) for r in held])]
        for cfg in S.B.CONFIGS:
            for loss in S.B.LOSSES:
                for seed in range(5):
                    for budget in (20, 80):
                        S.check()
                        path = S.ROUND12 / 'N9/results' / tag / 'models' / f'{cfg}_{loss}_s{seed}' / f'held_{budget}.npz'
                        arrays = S.B.load(path)
                        decisions_path = S.ROUND12 / 'N12/results' / tag / f'{cfg}_{loss}_s{seed}_b{budget}.json'
                        original = json.loads(decisions_path.read_text())
                        decisions = {a[0]: a[1:] for a in original['decisions_key_choice_deficit']}
                        paths += [path, decisions_path]
                        records = []
                        for kid, radius in selected.items():
                            r = rows[kid]
                            j = positions[kid]
                            assert arrays['key_ids'][j] == kid
                            z = arrays['logits'][offsets[j]:offsets[j+1]]
                            energy = z[np.arange(len(z))[None, :], r.F].sum(1)
                            p = np.exp(energy-energy.max())
                            p /= p.sum()
                            marginal = np.bincount((r.F+4*np.arange(len(z))).ravel(),
                                                   weights=np.repeat(p, len(z)),
                                                   minlength=4*len(z)).reshape(-1, 4)
                            error = float(np.max(np.abs(marginal-r.target)))
                            difference, true, data = S.action_data(tag, r)
                            means = p @ data['Q']
                            choice = int(np.flatnonzero(means >= means.max()-BUFFER)[0])
                            truth = data['Q'][r.posterior].astype(np.int64).sum(0)
                            deficit = int(truth.max()-truth[choice])
                            assert decisions[kid] == [choice, deficit]
                            calibration = (radius['radius_kind'] == 'infinite'
                                           or error < float(F(radius['radius_exact']))-BUFFER)
                            clear = abs(float(means[1]-means[0])) > BUFFER
                            screen = calibration and clear
                            assert not screen or deficit == 0
                            records.append({
                                'key_id': kid, 'reach': r.count, 'max_holder_marginal_error': error,
                                'radius_kind': radius['radius_kind'], 'radius_exact': radius['radius_exact'],
                                'calibration_condition_with_buffer': calibration,
                                'outside_numerical_action_tie': clear, 'screen_positive': screen,
                                'choice': choice, 'actual_integer_deficit': deficit,
                                'model_action_value_difference': float(means[1]-means[0]),
                            })
                        fit = {'tag': tag, 'config': cfg, 'loss': loss, 'seed': seed, 'budget': budget,
                               'n_keys': len(records), 'n_screen_positive': sum(r['screen_positive'] for r in records),
                               'n_actual_wrong': sum(r['actual_integer_deficit'] > 0 for r in records),
                               'n_screen_positive_wrong': sum(r['screen_positive'] and r['actual_integer_deficit'] > 0 for r in records)}
                        fit['coverage_fraction'] = fit['n_screen_positive']/fit['n_keys']
                        fits.append(fit)
                        S.save(TASK / 'results/screen' / tag / f'{cfg}_{loss}_s{seed}_b{budget}.json',
                               fit | {'records': records, 'source_hashes': {str(path): S.sha(path), str(decisions_path): S.sha(decisions_path)}})
    contrasts = {}
    for tag in S.TAGS:
        for cfg in S.B.CONFIGS:
            for budget in (20, 80):
                values = [next(f['coverage_fraction'] for f in fits if (f['tag'], f['config'], f['loss'], f['seed'], f['budget']) == (tag, cfg, 'joint', s, budget))
                          - next(f['coverage_fraction'] for f in fits if (f['tag'], f['config'], f['loss'], f['seed'], f['budget']) == (tag, cfg, 'marginal', s, budget)) for s in range(5)]
                from scipy.stats import t
                mean = float(np.mean(values))
                half = float(t.ppf(.975, 4)*np.std(values, ddof=1)/np.sqrt(5))
                contrasts[f'{tag}/{cfg}/{budget}'] = {
                    'mean': mean, 'ci95': [mean-half, mean+half], 'n_optimizer_seeds': 5,
                    'values': values, 'scope': 'Paired t95%df4 optimizer-only, known fixed keys, secondary/unadjusted.'}
    assert all(S.sha(Path(p)) == value for group in binding.values() for p, value in group.items())
    S.save(TASK / 'results/screen_inputs.json', binding['inputs'])
    S.save(TASK / 'results/screen_summary.json', {
        'utc': S.stamp(), 'fits': fits, 'n_frozen_recipes': len(fits),
        'n_decisions': sum(f['n_keys'] for f in fits), 'coverage_contrasts': contrasts,
        'scope': 'Numerical buffered sufficient-condition screen on frozen known models/keys, not rigorous exp/log enclosures or new replication.'})
    S.log(TASK, 'Frozen-model calibration screen complete; all outcomes retained, separate screen reader next.')


if __name__ == '__main__':
    main()
