import json
import sys
from fractions import Fraction as F
from pathlib import Path

TASK = Path(__file__).resolve().parent
sys.path.insert(0, str(TASK.parent / 'N20'))
from study import B, save, sha, stamp
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    complete = json.loads((TASK / 'results/complete.json').read_text())
    verification = json.loads((TASK / 'results/verification.json').read_text())
    assert verification['n_numerical_fits_checked'] == 128
    lines = [
        '# N24 — numerical product oracle versus adversarial belief witnesses', '',
        '**Separate forward/exact-regret checks passed; numerical results pending external review.**', '',
        'Both predeclared numerical procedures decode zero true action regret '
        'on all 19 decision-relevant N22 contexts, out of 64 selected. The '
        'four exact wrong-winner action witnesses from N22 remain valid: '
        'they are other marginal-consistent beliefs, not these product '
        'oracle candidates. Thus the new correlation counterexamples do '
        'not by themselves demonstrate a product-family or learned-model '
        'decision failure.', '',
        '| condition / procedure | fixed contexts | decision-relevant | positive regret | solver status failures | marginal residual >1e-8 | ambiguous relevant action margin | maximum residual |',
        '|---|---:|---:|---:|---:|---:|---:|---:|',
    ]
    all_records = {}
    for tag, summary in complete['summaries'].items():
        all_records[tag] = json.loads((TASK / 'results' / tag / 'contexts.json').read_text())
        for name, s in summary['fits'].items():
            lines.append(f"| {tag}/{name} | {summary['n_contexts']} | {s['n_decision_relevant']} | "
                         f"{s['n_positive_regret']} | {s['n_optimizer_status_failures']} | "
                         f"{s['n_marginal_threshold_failures']} | {s['n_ambiguous_relevant_actions']} | "
                         f"{s['max_marginal_residual_numeric']:.9g} |")
    lines += [
        '', 'No sampling CI applies: these are deterministic oracle fits on '
        'a known fixed finite subset. True regret is an exact fraction from '
        'the integer game tables, conditional on numerical decoding. There '
        'is no trained agent, fresh-hand replication or game-score gain.', '',
        '## The numerical caveat is substantive', '',
        'The larger iteration cap does not provide independent confirmation '
        'here. Both runs use the same start and tolerances and terminate '
        'before the original 2,000-iteration cap, producing identical choices. '
        'The 20,000 cap therefore was not a binding refinement. All solver '
        'status failures and residual-threshold failures remain in the raw '
        'results. Raising the cap did not turn them into certified optima.', '',
        'Small moment residuals and stable decisions are diagnostics, not '
        'an exact proof of the ideal maximum-entropy/product projection. '
        'An ambiguous top-two margin can include a tie between two genuinely '
        'optimal actions; that flag is not automatically a wrong decision. '
        'A rigorous oracle-decision certificate would need a controlled '
        'optimization/numerical-error bound; that is proposed as N25. '
        'This report deliberately says numerical oracle candidate rather '
        'than solved exact I-projection.', '',
        '## The four N22 witness actions versus the numerical candidates', '',
        '| context / adversarial action | exact adversarial true regret | default / tight oracle choices | oracle true regret |',
        '|---|---|---|---|',
    ]
    witnesses = [json.loads(p.read_text()) for p in sorted((TASK.parent / 'N22/results/witnesses').glob('*.json'))]
    for w in witnesses:
        row = next(r for r in all_records[w['tag']] if r['key_id'] == w['key_id'])
        default, tight = row['fits']['default'], row['fits']['tight']
        lines.append(f"| {w['tag']}/{w['key_id']}, card {w['actions'][w['inferior_unique_winner_index']]} | "
                     f"{w['true_regret_exact']} | {w['actions'][default['choice_index']]} / "
                     f"{w['actions'][tight['choice_index']]} | "
                     f"{default['true_regret_exact']} / {tight['true_regret_exact']} |")
    lines += [
        '', 'These are four alternative-belief action witnesses at three '
        'known contexts, not four independent performance trials. The oracle '
        'uses the exact posterior to fit per-context potentials; it is '
        'privileged and not deployable. A sparse adversarial belief need '
        'not belong to the conditional-product family or the unused low-rank '
        'N16 network family.', '',
        '## Checks and files', '',
        'The independent reader imports no optimizer. It rebuilds all factor '
        'energies, normalized probabilities, holder-moment errors, action '
        'values/choices and exact true regrets from each saved theta and '
        'the N22 integer tables. It reproduces every aggregate and flag. '
        'The game/payoff/support correctness is inherited from the separate '
        'complete N22 replay and frozen hashes.', '',
        'Files: PROTOCOL.md, run.py, verify.py, report.py, append-only STATUS '
        'and all 128 saved theta/probability/diagnostic records. Exact commands, '
        'absolute UTC cutoffs and per-fit checkpoints are in STATUS and '
        'launch receipts. No stochastic seed namespace, new simulation, '
        'random start, old-model change, parameter retune, commit or push. '
        'New results and any future optimization-bound interpretation '
        'remain local pending external audit; no novelty claim.', '',
    ]
    (TASK / 'RESULTS.md').write_text('\n'.join(lines), encoding='utf-8')
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout='constrained')
    x = B.np.arange(len(witnesses))
    axes[0].bar(x, [float(F(w['true_regret_exact'])) for w in witnesses],
                label='Exact adversarial-belief action')
    axes[0].plot(x, [0]*len(witnesses), 'ko', label='Numerical product-oracle candidates')
    labels = [f"{'NT' if w['tag'].endswith('t-1') else 'trump'} {w['key_id']}\ncard {w['actions'][w['inferior_unique_winner_index']]}" for w in witnesses]
    axes[0].set_xticks(x, labels, fontsize=8)
    axes[0].set_ylabel('True current-action regret (hero points)')
    axes[0].set_title('4 exact action witnesses at 3 known contexts')
    axes[0].legend(fontsize=7)
    axes[0].grid(axis='y', alpha=.2)
    defaults = [r['fits']['default'] for records in all_records.values() for r in records]
    counts = [sum(not r['optimizer_success'] for r in defaults),
              sum(not r['marginal_threshold_pass'] for r in defaults),
              sum(r['decision_relevant'] and not r['action_unambiguous'] for r in defaults)]
    axes[1].bar(range(3), counts, color='darkorange')
    axes[1].set_xticks(range(3), ['Solver status\n64 fits', 'Residual flag\n64 fits', 'Ambiguous action\n19 relevant'], fontsize=8)
    axes[1].set_ylabel('Number of flagged default numerical candidates')
    axes[1].set_title('Numerical caveats retained\nNo exact optimum claim', fontsize=11)
    axes[1].grid(axis='y', alpha=.2)
    fig.suptitle('Known finite toy contexts; no sampling confidence intervals\nPrivileged numerical oracle, not a trained model; pending external review', fontsize=11)
    for ext in ('png', 'pdf'):
        fig.savefig(TASK / 'results' / f'product_oracle_controls.{ext}', dpi=180)
    plt.close(fig)
    save(TASK / 'results/report_manifest.json', {
        'utc': stamp(), 'report_sha256': sha(TASK / 'RESULTS.md'),
        'verification_sha256': sha(TASK / 'results/verification.json'),
        'figure_sha256': sha(TASK / 'results/product_oracle_controls.png'),
        'source_sha256': sha(Path(__file__))})
    print('N24 qualified-null report and numerical caveat figure written', flush=True)


if __name__ == '__main__':
    main()
