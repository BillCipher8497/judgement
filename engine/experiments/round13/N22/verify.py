"""Separate private reach, manual transitions and exact all-actions LP audit."""
import json
import os
import sys
import time
from fractions import Fraction as F
from pathlib import Path

TASK = Path(__file__).resolve().parent
ROUND12 = TASK.parents[1] / 'round12'
sys.path.insert(0, str(ROUND12 / 'N9'))
import n9lib as B
from reference import direct_posterior, legal, winner
from bounded_ta import ta_card, clear_mid
from judgement.cfr.heuristics import myopic_bid
from common import save, sha, stamp, log


def manual(g, hands, hero, history, root):
    left = [list(map(int, h)) for h in hands]
    won, trick, leader = [0]*4, [], 0
    for card in history[4:]:
        p = (leader+len(trick)) % 4
        assert card in legal(g, left[p], trick)
        left[p].remove(card)
        trick.append((p, card))
        if len(trick) == 4:
            leader = winner(g, trick)
            won[leader] += 1
            trick = []
    h = history
    first = True
    while len(h) < 4+4*g.n:
        p = (leader+len(trick)) % 4
        choices = legal(g, left[p], trick)
        if first:
            assert p == hero
            card, first = root, False
        else:
            card = choices[0] if len(choices) == 1 else ta_card(g, p, tuple(hands[p]), h)
        assert card in choices
        left[p].remove(card)
        trick.append((p, card))
        h += (card,)
        if len(trick) == 4:
            leader = winner(g, trick)
            won[leader] += 1
            trick = []
    return 10+history[hero] if won[hero] == history[hero] else 0


def main():
    out = TASK / 'results'
    frozen = json.loads((out / 'sources.json').read_text())
    for group in ('sources', 'inputs'):
        assert all(sha(Path(p)) == value for p, value in frozen[group].items())
    selectors = json.loads((out / 'selection.json').read_text())
    resource_failure = (out / 'scope_failure.json').exists()
    keys_checked = integer_checks = endpoint_checks = 0
    summaries = {}
    for tag in ('S3R4n3_t0', 'S3R4n3_t-1'):
        g = B.game(tag)
        with B.np.load(ROUND12 / 'N2/results' / tag / 'posterior_supports.npz') as z:
            keys = z['keys']
        old = json.loads((ROUND12 / 'N11/results' / tag / 'selection.json').read_text())
        expected = []
        pilot = []
        for actor in range(4):
            candidates = [i for i in old['indices'] if B.decode(keys[i])[0] == actor]
            chosen = candidates if len(candidates) <= 8 else [candidates[j*(len(candidates)-1)//7] for j in range(8)]
            expected.extend(chosen)
            if chosen:
                pilot.append(chosen[0])
        assert selectors[tag]['indices'] == expected and selectors[tag]['pilot_indices'] == pilot
        selected = pilot if resource_failure else expected
        assert {int(p.stem) for p in (out / tag).glob('*.npz')} == set(selected)
        records = [] if resource_failure else json.loads((out / tag / 'contexts.json').read_text())
        by_id = {r['key_id']: r for r in records}
        for kid in selected:
            assert time.time() < float(os.environ['JUDGEMENT_JOB_DEADLINE'])
            path = out / tag / f'{kid:07d}.npz'
            data = B.load(path)
            assert sha(path) == json.loads(path.with_suffix('.json').read_text())['table_sha256']
            hero, hand, history = B.decode(keys[kid])
            assert hero == int(data['hero']) and hand == tuple(map(int, data['hand']))
            assert history == tuple(map(int, data['history']))
            all_worlds, reached = direct_posterior(g, hero, hand, history, myopic_bid, ta_card)
            cached = [tuple(tuple(map(int, h)) for h in w) for w in data['hands']]
            assert set(cached) == set(all_worlds)
            actual_posterior = [i for i, w in enumerate(cached) if w in reached]
            assert actual_posterior == data['posterior'].tolist()
            unseen = sorted(set(g.deck)-set(hand)-set(history[4:]))
            assert unseen == data['unseen'].tolist()
            opponents = [(hero+k) % 4 for k in (1, 2, 3)]
            for w, hands in enumerate(cached):
                owners = [next(k for k, p in enumerate(opponents) if c in hands[p]) for c in unseen]
                assert owners == data['owners'][w].tolist()
                for a, action in enumerate(data['actions']):
                    assert manual(g, hands, hero, history, int(action)) == data['Q'][w, a]
                    integer_checks += 1
            clear_mid()
            keys_checked += 1
            save(out / 'verification_progress.json', {'utc': stamp(), 'keys': keys_checked, 'integer_values': integer_checks})
            if resource_failure:
                continue
            record = by_id[kid]
            Q, owners, posterior = data['Q'], data['owners'], data['posterior']
            values = [F(sum(int(v) for v in Q[posterior, a]), len(posterior)) for a in range(Q.shape[1])]
            assert list(map(str, values)) == record['true_values_exact']
            inferior = [i for i, value in enumerate(values) if value < max(values)]
            assert [r['action_index'] for r in record['cases']] == inferior
            assert record['no_true_inferior_action'] == (not inferior)
            for case in record['cases']:
                i = case['action_index']
                cert = case['certificate']
                assert cert['certified']
                W, actions = Q.shape
                x = [F(cert['primal'].get(str(j), '0')) for j in range(W+1+actions-1)]
                y = list(map(F, cert['dual']))
                m0 = 1+3*len(unseen)
                assert len(y) == m0+actions-1 and min(x) >= 0
                q, z = x[:W], x[W]
                assert sum(q) == 1
                target = []
                for c in range(len(unseen)):
                    for k in range(3):
                        b = F(sum(int(owners[int(j), c] == k) for j in posterior), len(posterior))
                        target.append(b)
                        assert sum((q[w] for w, a in enumerate(owners) if a[c] == k), F(0)) == b
                others = [j for j in range(actions) if j != i]
                margins = []
                H = int(data['hit'])
                for j, other in enumerate(others):
                    delta = sum((q[w]*int(Q[w, i]-Q[w, other]) for w in range(W)), F(0))
                    assert -delta+z+x[W+1+j] == H and y[m0+j] <= 0
                    margins.append(delta)
                assert sum(y[m0:]) <= -1
                for w, allocation in enumerate(owners):
                    bound = y[0] + sum((y[1+3*c+int(k)] for c, k in enumerate(allocation)), F(0))
                    bound += sum((y[m0+j]*int(Q[w, other]-Q[w, i]) for j, other in enumerate(others)), F(0))
                    assert bound <= 0
                dual = y[0] + sum((b*v for b, v in zip(target, y[1:m0])), F(0)) + H*sum(y[m0:])
                assert -z == dual == F(cert['objective_exact'])
                margin = z-H
                assert margin == F(case['maximum_unique_winner_margin_exact']) == min(margins)
                classification = 'strict inferior winner' if margin > 0 else 'top tie' if margin == 0 else 'excluded from top'
                assert case['classification'] == classification
                assert F(case['true_regret_exact']) == max(values)-values[i] > 0
                endpoint_checks += 1
        if not resource_failure:
            summary = json.loads((out / tag / 'summary.json').read_text())
            assert summary['n_contexts'] == len(selected)
            assert summary['n_decision_relevant'] == sum(bool(r['cases']) for r in records)
            strict = sum(any(F(c['maximum_unique_winner_margin_exact']) > 0 for c in r['cases']) for r in records)
            tied = sum(any(F(c['maximum_unique_winner_margin_exact']) == 0 for c in r['cases']) for r in records)
            assert summary['n_strict_wrong_winner_possible'] == strict
            assert summary['n_top_tie_possible'] == tied
            assert summary['n_uncertified_action_cases'] == 0
            summaries[tag] = summary
    assert keys_checked == (8 if resource_failure else 64)
    save(out / 'verification.json', {
        'utc': stamp(), 'n_contexts': keys_checked, 'n_integer_world_action_values': integer_checks,
        'n_exact_maximum_margin_certificates': endpoint_checks,
        'all_private_reach_manual_payoffs_and_dual_certificates_pass': True,
        'resource_scope_failure': resource_failure, 'summaries': summaries,
        'source_sha256': sha(Path(__file__)),
        'scope': 'Separate Codex state/LP check, fixed private continuation, new artifacts pending external audit.'})
    log(TASK, 'N22 separate private reach/manual transition/all-actions LP audit passed.')


if __name__ == '__main__':
    main()
