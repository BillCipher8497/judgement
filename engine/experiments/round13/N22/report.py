import json
import sys
from fractions import Fraction as F
from pathlib import Path

TASK = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK.parent / 'N20'))
import study as S


def main():
    out = TASK / 'results'
    verification = json.loads((out / 'verification.json').read_text())
    assert verification['all_private_reach_manual_payoffs_and_dual_certificates_pass']
    if verification['resource_scope_failure']:
        (TASK / 'RESULTS.md').write_text(
            '# N22 — resource scope failure\n\nThe fixed timing pilot failed '
            'its predeclared resource gate. All eight pilot tables were independently '
            'replayed. The 64-context scientific primary did not run; no null '
            'about correlation relevance is inferred. Original targets, sources '
            'and pilot are preserved; all artifacts remain local pending review.\n', encoding='utf-8')
        return
    complete = json.loads((out / 'complete.json').read_text())
    witnesses = []
    total_cases = 0
    for tag in ('S3R4n3_t0', 'S3R4n3_t-1'):
        records = json.loads((out / tag / 'contexts.json').read_text())
        for r in records:
            table = S.B.load(out / tag / f"{r['key_id']:07d}.npz")
            for case in r['cases']:
                total_cases += 1
                if case['classification'] != 'strict inferior winner':
                    continue
                W = len(table['owners'])
                q = [F(case['certificate']['primal'].get(str(i), '0')) for i in range(W)]
                expected = [sum((p*int(v) for p, v in zip(q, table['Q'][:, a])), F(0))
                            for a in range(table['Q'].shape[1])]
                i = case['action_index']
                assert all(expected[i] > v for j, v in enumerate(expected) if j != i)
                witness = {
                    'tag': tag, 'key_id': r['key_id'], 'hero': int(table['hero']),
                    'own_initial_hand': table['hand'].tolist(),
                    'public_history': table['history'].tolist(),
                    'unseen_cards': table['unseen'].tolist(),
                    'actions': table['actions'].tolist(),
                    'worlds': table['hands'].tolist(), 'owners': table['owners'].tolist(),
                    'world_action_scores': table['Q'].tolist(),
                    'posterior_indices': table['posterior'].tolist(),
                    'alternative_belief': {str(j): str(p) for j, p in enumerate(q) if p},
                    'true_action_values_exact': r['true_values_exact'],
                    'alternative_action_values_exact': list(map(str, expected)),
                    'inferior_unique_winner_index': i,
                    'true_regret_exact': case['true_regret_exact'],
                    'maximum_winning_margin_exact': case['maximum_unique_winner_margin_exact'],
                    'table_sha256': S.sha(out / tag / f"{r['key_id']:07d}.npz"),
                    'scope': 'Exact finite fixed-private-TA continuation witness; not learned model, belief-adaptive BR or prevalence.'}
                path = out / 'witnesses' / f"{tag}_{r['key_id']:07d}_a{i}.json"
                S.save(path, witness)
                witnesses.append((path, witness))
    lines = [
        '# N22 — correct holder marginals can fail with further private choices', '',
        '**Separate Codex world/reach/payoff/dual checks passed; new finite witnesses pending external audit.**', '',
        'Among 64 fixed three-card contexts, 19 have genuinely different '
        'true action values. Three admit an exact-marginal-consistent belief '
        'that UNIQUELY selects a truly inferior action. The other 45 contexts '
        'have equal true action values and provide no power to detect current '
        'regret. These are complete counts of a deliberately chosen known '
        'diagnostic subset, not prevalence estimates or sampling inference.', '',
        '| condition | selected / exact reach | all true actions tied | decision-relevant | strict inferior winner possible | top tie possible | uncertified action cases |',
        '|---|---:|---:|---:|---:|---:|---:|',
    ]
    for tag, a in complete['summaries'].items():
        lines.append(f"| {tag} | {a['n_contexts']} / {a['reach']} | {a['n_no_true_inferior_action']} | "
                     f"{a['n_decision_relevant']} | {a['n_strict_wrong_winner_possible']} | "
                     f"{a['n_top_tie_possible']} | {a['n_uncertified_action_cases']} |")
    lines += [
        '', 'Top-tie and strict-winner context counts can overlap for different '
        'inferior actions. No sampling confidence interval applies to the '
        'enumerated values or exact LP bounds.', '',
        '## What changed from N19', '',
        'The hero retains all three cards at the current action, so future '
        'hero choices remain. After forcing the current card, EVERY player '
        'uses the same fixed private TA continuation, seeing only its own '
        'initial hand and public history. This is not an optimal '
        'belief-adaptive private best response, not PIMC/MaxN and not a '
        'strategy-fusion repair. These new payoff tables are separate from '
        'N11\'s PI/private-BR tables.', '',
        'N19\'s two-card result remains correct on its fixed contexts. N22 '
        'establishes that first-order marginal identification does not extend '
        'universally to this private multi-step continuation. It does NOT '
        'establish that the conditional-product I-projection fails here, '
        'that the low-rank N16 network can represent these beliefs, or that '
        'a correlation-aware trained student improves play. Those require '
        'new controlled tasks. No isolated causal effect of card count is '
        'claimed from different context sets.', '',
        '## All positive witnesses', '',
        '| condition / key / chosen action | true action values | alternative-belief values | actual true regret | strict all-action winning margin |',
        '|---|---|---|---|---|',
    ]
    for path, w in sorted(witnesses, key=lambda pair: (pair[1]['tag'], pair[1]['key_id'], pair[1]['inferior_unique_winner_index'])):
        i = w['inferior_unique_winner_index']
        lines.append(f"| {w['tag']}/{w['key_id']}, card {w['actions'][i]} | "
                     f"{w['true_action_values_exact']} | {w['alternative_action_values_exact']} | "
                     f"{w['true_regret_exact']} | {w['maximum_winning_margin_exact']} |")
    lines += [
        '', 'Every witness saves ALL structural worlds, integer action scores, '
        'true posterior indices, exact alternative belief weights and matching '
        'marginals. No family restriction is imposed on the alternative belief; '
        'it can place mass on worlds excluded by the known private-profile '
        'posterior. This is the same misspecified-belief domain as N19, not '
        'a second correct Bayesian posterior for the declared profile.', '',
        '## Verification and resource limits', '',
        f"The separate verifier re-enumerated all 64 reaching supports and manually replayed "
        f"all {verification['n_integer_world_action_values']} structural-world/action integer values "
        f"using separate legal/winner/score transitions. It checked all {total_cases} "
        'inferior-action maximum-margin LPs with exact primal feasibility, '
        'all dual inequalities and zero gaps. Comparing against EVERY legal '
        'action prevents a candidate from merely beating one of several '
        'true-optimal ties. Shared fixed policy functions define the task; '
        'these are same-investigator checks, not external approval.', '',
        'The full selector was frozen before values: eight evenly spaced '
        'contexts per original N11 actor/condition list. The eight-context '
        'timing pilot passed its predeclared resource forecast and was included '
        'in the fixed 64, not added as extra trials. Fresh scientific and '
        'verification deadlines/cadences are in append-only STATUS and launches. '
        'No random sampling, new seed namespace, fit, game, old source/data '
        'change, optimizer-count extension or threshold retuning occurred.', '',
        'Code: study22.py, run.py, verify.py, self_check.py, report.py, '
        'check_witnesses.py. Data: every table and margin certificate under '
        'results/, all positive full-world exports under results/witnesses/. '
        'A third algebra-only reader checks those exports without importing '
        'game, optimizer or primary solver code. New witnesses remain local '
        'pending external audit; no novelty, general game or 52-card claim.', '',
    ]
    (TASK / 'RESULTS.md').write_text('\n'.join(lines), encoding='utf-8')
    S.save(out / 'report_manifest.json', {
        'utc': S.stamp(), 'report_sha256': S.sha(TASK / 'RESULTS.md'),
        'verification_sha256': S.sha(out / 'verification.json'),
        'witnesses': {str(path.relative_to(out)): S.sha(path) for path, _ in witnesses},
        'source_sha256': S.sha(Path(__file__))})
    print('N22 full report and all positive world-level witnesses exported', flush=True)


if __name__ == '__main__':
    main()
