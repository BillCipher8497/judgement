"""Algebra only: no optimizer, game implementation or primary reader import."""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

TASK = Path(__file__).resolve().parent


def main():
    files = sorted((TASK / 'results/witnesses').glob('*.json'))
    assert files
    checked = []
    for path in files:
        w = json.loads(path.read_text())
        owners = w['owners']
        Q = w['world_action_scores']
        post = w['posterior_indices']
        q = [F(w['alternative_belief'].get(str(i), '0')) for i in range(len(owners))]
        assert min(q) >= 0 and sum(q) == 1 and len(post) == len(set(post))
        for c in range(len(owners[0])):
            for k in range(3):
                prior = F(sum(int(owners[i][c] == k) for i in post), len(post))
                alternative = sum((value for value, a in zip(q, owners) if a[c] == k), F(0))
                assert prior == alternative
        true = [F(sum(Q[i][a] for i in post), len(post)) for a in range(len(w['actions']))]
        alternative = [sum((value*row[a] for value, row in zip(q, Q)), F(0))
                       for a in range(len(w['actions']))]
        action = w['inferior_unique_winner_index']
        assert true[action] < max(true)
        assert all(alternative[action] > value for i, value in enumerate(alternative) if i != action)
        gap = min(alternative[action]-value for i, value in enumerate(alternative) if i != action)
        assert gap == F(w['maximum_winning_margin_exact']) > 0
        assert max(true)-true[action] == F(w['true_regret_exact']) > 0
        assert list(map(str, true)) == w['true_action_values_exact']
        assert list(map(str, alternative)) == w['alternative_action_values_exact']
        checked.append({'file': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                        'exact_marginals_and_strict_wrong_winner_pass': True})
    result = {'n_positive_action_witnesses': len(checked), 'checks': checked,
              'scope': 'Independent algebra-only witness check; policy/payoff correctness comes from separate manual replay; external audit pending.'}
    (TASK / 'results/witness_algebra_check.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(f'All {len(checked)} positive action witnesses pass algebra-only checks', flush=True)


if __name__ == '__main__':
    main()
