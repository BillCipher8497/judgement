import json
import math
import os
import sys
import time
from fractions import Fraction as F
from pathlib import Path

TASK = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK.parent / 'N20'))
import study as S
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp


def main():
    out = TASK / 'results'
    out.mkdir(exist_ok=True)
    source = TASK.parent / 'N22/results'
    verified = json.loads((source / 'verification.json').read_text())
    assert verified['n_contexts'] == 64 and not verified['resource_scope_failure']
    selectors = json.loads((source / 'selection.json').read_text())
    inputs = [source / 'verification.json', source / 'complete.json', source / 'selection.json']
    inputs += [source / tag / f'{kid:07d}.npz' for tag, selection in selectors.items() for kid in selection['indices']]
    frozen = S.freeze(out, [TASK / p for p in ('run.py', 'verify.py', 'PROTOCOL.md')], inputs)
    summaries = {}
    for tag, selection in selectors.items():
        records = []
        for kid in selection['indices']:
            S.guard(frozen)
            table = S.B.load(source / tag / f'{kid:07d}.npz')
            owners, post, Q = table['owners'], table['posterior'], table['Q']
            W, U = owners.shape
            features = np.array([[(row[c] == k) for c in range(U) for k in range(3)]
                                 for row in owners], float)
            target = features[post].mean(0)
            truth = [F(sum(int(v) for v in Q[post, a]), len(post)) for a in range(Q.shape[1])]

            def objective(theta):
                energies = features @ theta
                z = logsumexp(energies)
                p = np.exp(energies-z)
                return float(z-theta@target-math.log(len(post))), features.T@p-target

            fits = {}
            for name, limit in (('default', 2000), ('tight', 20000)):
                S.check()
                path = out / tag / f'{kid:07d}_{name}.json'
                if path.exists():
                    record = json.loads(path.read_text())
                else:
                    opt = minimize(objective, np.zeros(3*U), jac=True, method='L-BFGS-B',
                                   options={'maxiter': limit, 'gtol': 1e-12, 'ftol': 1e-16})
                    cost, gradient = objective(opt.x)
                    energy = features@opt.x
                    probabilities = np.exp(energy-logsumexp(energy))
                    values = probabilities@Q
                    choice = int(np.flatnonzero(values >= values.max()-1e-10)[0])
                    ordered = sorted(map(float, values))
                    margin = ordered[-1]-ordered[-2]
                    residual = float(np.max(np.abs(gradient)))
                    record = {
                        'key_id': kid, 'fit': name, 'max_iterations': limit,
                        'theta': opt.x.tolist(), 'probabilities': probabilities.tolist(),
                        'joint_KL_numeric': cost, 'max_holder_marginal_error_numeric': residual,
                        'optimizer_success': bool(opt.success), 'optimizer_message': str(opt.message),
                        'iterations': int(opt.nit), 'predicted_action_values_numeric': values.tolist(),
                        'choice_index': choice, 'action_margin_numeric': margin,
                        'marginal_threshold_pass': residual <= 1e-8,
                        'action_unambiguous': margin >= 1e-6,
                        'true_values_exact': list(map(str, truth)),
                        'true_regret_exact': str(max(truth)-truth[choice]),
                        'decision_relevant': min(truth) < max(truth),
                    }
                    S.save(path, record)
                fits[name] = record
            records.append({'key_id': kid, 'fits': fits,
                            'choices_stable': fits['default']['choice_index'] == fits['tight']['choice_index']})
            S.save(out / 'progress.json', {'utc': S.stamp(), 'tag': tag, 'contexts': len(records), 'target': len(selection['indices'])})
        summary = {'n_contexts': len(records), 'n_choices_changed': sum(not r['choices_stable'] for r in records), 'fits': {}}
        for name in ('default', 'tight'):
            fits = [r['fits'][name] for r in records]
            relevant = [r for r in fits if r['decision_relevant']]
            summary['fits'][name] = {
                'n_decision_relevant': len(relevant),
                'n_positive_regret': sum(F(r['true_regret_exact']) > 0 for r in relevant),
                'n_optimizer_status_failures': sum(not r['optimizer_success'] for r in fits),
                'n_marginal_threshold_failures': sum(not r['marginal_threshold_pass'] for r in fits),
                'n_ambiguous_relevant_actions': sum(not r['action_unambiguous'] for r in relevant),
                'max_marginal_residual_numeric': max(r['max_holder_marginal_error_numeric'] for r in fits),
                'sampling_CI': None,
            }
        S.save(out / tag / 'contexts.json', records)
        S.save(out / tag / 'summary.json', summary)
        summaries[tag] = summary
    S.full_input_check(frozen)
    S.save(out / 'complete.json', {'utc': S.stamp(), 'summaries': summaries,
                                 'scope': 'Deterministic privileged numerical product-oracle fits; no exact optimum/learning/game gain claim.'})
    S.log(TASK, 'N24 fixed numerical-oracle fits complete; separate forward/arithmetic reader next.')


if __name__ == '__main__':
    main()
