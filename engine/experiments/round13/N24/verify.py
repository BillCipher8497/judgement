"""Independent no-optimizer reconstruction of each saved numerical candidate."""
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
    frozen = json.loads((TASK / 'results/sources.json').read_text())
    for group in frozen.values():
        assert all(sha(Path(p)) == value for p, value in group.items())
    complete = json.loads((TASK / 'results/complete.json').read_text())
    checked = 0
    for tag, summary in complete['summaries'].items():
        records = json.loads((TASK / 'results' / tag / 'contexts.json').read_text())
        recomputed = {'default': [], 'tight': []}
        changed = 0
        for row in records:
            assert time.time() < float(os.environ['JUDGEMENT_JOB_DEADLINE'])
            kid = row['key_id']
            table = B.load(TASK.parent / 'N22/results' / tag / f'{kid:07d}.npz')
            owners, post, Q = table['owners'], table['posterior'], table['Q']
            true = [F(sum(int(v) for v in Q[post, a]), len(post)) for a in range(Q.shape[1])]
            choices = []
            for name, result in row['fits'].items():
                assert result == json.loads((TASK / 'results' / tag / f'{kid:07d}_{name}.json').read_text())
                theta = result['theta']
                scores = [math.fsum(theta[3*c+int(k)] for c, k in enumerate(w)) for w in owners]
                mx = max(scores)
                denominator = math.fsum(math.exp(v-mx) for v in scores)
                logZ = mx+math.log(denominator)
                probabilities = [math.exp(v-mx)/denominator for v in scores]
                assert max(abs(a-b) for a, b in zip(probabilities, result['probabilities'])) < 1e-9
                KL = logZ - math.fsum(scores[int(i)] for i in post)/len(post) - math.log(len(post))
                assert abs(KL-result['joint_KL_numeric']) < 1e-8
                errors = []
                for c in range(owners.shape[1]):
                    for k in range(3):
                        p = math.fsum(v for v, w in zip(probabilities, owners) if w[c] == k)
                        target = sum(int(owners[int(i), c] == k) for i in post)/len(post)
                        errors.append(abs(p-target))
                residual = max(errors)
                assert abs(residual-result['max_holder_marginal_error_numeric']) < 1e-9
                values = [math.fsum(p*int(v) for p, v in zip(probabilities, Q[:, a])) for a in range(Q.shape[1])]
                choice = next(i for i, value in enumerate(values) if value >= max(values)-1e-10)
                assert choice == result['choice_index']
                assert max(true)-true[choice] == F(result['true_regret_exact'])
                assert list(map(str, true)) == result['true_values_exact']
                margin = sorted(values)[-1]-sorted(values)[-2]
                assert abs(margin-result['action_margin_numeric']) < 1e-8
                assert result['marginal_threshold_pass'] == (residual <= 1e-8)
                assert result['action_unambiguous'] == (margin >= 1e-6)
                choices.append(choice)
                recomputed[name].append(result)
                checked += 1
            assert row['choices_stable'] == (len(set(choices)) == 1)
            changed += not row['choices_stable']
        assert summary['n_contexts'] == len(records) and summary['n_choices_changed'] == changed
        for name, fits in recomputed.items():
            s = summary['fits'][name]
            relevant = [r for r in fits if r['decision_relevant']]
            assert s['n_decision_relevant'] == len(relevant)
            assert s['n_positive_regret'] == sum(F(r['true_regret_exact']) > 0 for r in relevant)
            assert s['n_optimizer_status_failures'] == sum(not r['optimizer_success'] for r in fits)
            assert s['n_marginal_threshold_failures'] == sum(not r['marginal_threshold_pass'] for r in fits)
            assert s['n_ambiguous_relevant_actions'] == sum(not r['action_unambiguous'] for r in relevant)
    assert checked == 128
    save(TASK / 'results/verification.json', {
        'utc': stamp(), 'n_numerical_fits_checked': checked,
        'all_factor_normalizers_residuals_choices_exact_regrets_pass': True,
        'source_sha256': sha(Path(__file__)),
        'scope': 'No-optimizer separate Codex forward check; not an exact projection optimality certificate or external review.'})
    log(TASK, 'N24 independent forward/exact-regret check passed all 128 numerical fits.')


if __name__ == '__main__':
    main()
