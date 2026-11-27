"""Independent scalar normalizers/marginals and frozen decision screen."""
import json
import math
import os
import sys
import time
from fractions import Fraction as F
from pathlib import Path

TASK = Path(__file__).resolve().parent
ROUND12 = TASK.parents[1] / 'round12'
sys.path.insert(0, str(ROUND12 / 'N9'))
import n9lib as B
from common import save, sha, stamp, log


def main():
    inputs = json.loads((TASK / 'results/screen_inputs.json').read_text())
    assert all(sha(Path(p)) == value for p, value in inputs.items())
    summary = json.loads((TASK / 'results/screen_summary.json').read_text())
    checked = 0
    recomputed = []
    for tag in B.TAGS:
        rows = {r.kid: r for r in B.rows(B.load(ROUND12 / 'N9/results' / tag / 'data.npz'))}
        held = [r for r in rows.values() if r.split == 2]
        offsets = {}
        start = 0
        for r in held:
            offsets[r.kid] = (start, start+len(r.x))
            start += len(r.x)
        radii = {a['key_id']: a for a in json.loads(
            (TASK / 'results' / tag / 'contexts.json').read_text())}
        for fit in [f for f in summary['fits'] if f['tag'] == tag]:
            assert time.time() < float(os.environ['JUDGEMENT_JOB_DEADLINE'])
            cfg, loss, seed, budget = fit['config'], fit['loss'], fit['seed'], fit['budget']
            path = ROUND12 / 'N9/results' / tag / 'models' / f'{cfg}_{loss}_s{seed}' / f'held_{budget}.npz'
            arrays = B.load(path)
            saved = json.loads((TASK / 'results/screen' / tag /
                                f'{cfg}_{loss}_s{seed}_b{budget}.json').read_text())
            for p, expected in saved['source_hashes'].items():
                assert sha(Path(p)) == expected
            positive = wrong = 0
            for result in saved['records']:
                r = rows[result['key_id']]
                a, b = offsets[r.kid]
                logits = arrays['logits'][a:b]
                energy = [math.fsum(float(logits[c, k]) for c, k in enumerate(owners))
                          for owners in r.F]
                maximum = max(energy)
                denominator = math.fsum(math.exp(v-maximum) for v in energy)
                q = [math.exp(v-maximum)/denominator for v in energy]
                delta = F(0)
                max_error = 0.
                for c in range(len(r.x)):
                    for k in range(3):
                        value = math.fsum(p for p, owners in zip(q, r.F) if owners[c] == k)
                        truth = sum(int(r.F[int(i), c] == k) for i in r.posterior)/r.count
                        max_error = max(max_error, abs(value-truth))
                data = B.load(ROUND12 / 'N12/results' / tag / f'{r.kid:07d}.npz')
                expected = [math.fsum(p*int(v) for p, v in zip(q, data['Q'][:, j]))
                            for j in range(2)]
                choice = 1 if expected[1]-expected[0] > 1e-10 else 0
                v = [sum(int(row[j]) for row in data['Q'][r.posterior]) for j in range(2)]
                deficit = max(v)-v[choice]
                radius = radii[r.kid]
                calibration = radius['radius_kind'] == 'infinite' or max_error < float(F(radius['radius_exact']))-1e-10
                clear = abs(expected[1]-expected[0]) > 1e-10
                screen = calibration and clear
                assert abs(max_error-result['max_holder_marginal_error']) < 1e-11
                assert abs((expected[1]-expected[0])-result['model_action_value_difference']) < 1e-9
                assert (choice, deficit, calibration, clear, screen) == (
                    result['choice'], result['actual_integer_deficit'],
                    result['calibration_condition_with_buffer'],
                    result['outside_numerical_action_tie'], result['screen_positive'])
                assert not screen or deficit == 0
                positive += screen
                wrong += deficit > 0
                checked += 1
            assert fit['n_screen_positive'] == positive and fit['n_actual_wrong'] == wrong
            recomputed.append(fit)
        save(TASK / 'results/screen_verification_progress.json', {'utc': stamp(), 'decisions_checked': checked})
    assert checked == summary['n_decisions'] == 13440 and len(recomputed) == 240
    contrasts_checked = 0
    for key, interval in summary['coverage_contrasts'].items():
        tag, cfg, budget_text = key.split('/')
        budget = int(budget_text)
        values = []
        for seed in range(5):
            pair = {f['loss']: f['n_screen_positive']/f['n_keys'] for f in recomputed
                    if (f['tag'], f['config'], f['seed'], f['budget']) == (tag, cfg, seed, budget)}
            values.append(pair['joint']-pair['marginal'])
        mean = math.fsum(values)/5
        half = 2.7764451051977987*math.sqrt(math.fsum((v-mean)**2 for v in values)/20)
        assert abs(mean-interval['mean']) < 1e-12
        assert max(abs(a-b) for a, b in zip(interval['ci95'], [mean-half, mean+half])) < 1e-11
        contrasts_checked += 1
    save(TASK / 'results/screen_verification.json', {
        'utc': stamp(), 'n_frozen_recipes': 240, 'n_decisions': checked,
        'n_optimizer_only_coverage_intervals': contrasts_checked,
        'all_independent_marginals_decisions_screen_flags_pass': True,
        'source_sha256': sha(Path(__file__)),
        'scope': 'Numerical buffered screen, same known keys/models; exact radius certificates are a separate artifact.'})
    log(TASK, 'Separate frozen-model screen reader passed all 13,440 decisions and coverage intervals.')


if __name__ == '__main__':
    main()
