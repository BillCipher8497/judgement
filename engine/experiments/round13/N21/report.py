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
    screen_check = json.loads((TASK / 'results/screen_verification.json').read_text())
    screen = json.loads((TASK / 'results/screen_summary.json').read_text())
    assert verification['n_contexts'] == 224 and screen_check['n_decisions'] == 13440
    rows = {tag: json.loads((TASK / 'results' / tag / 'contexts.json').read_text()) for tag in B.TAGS}
    summaries = complete['summaries']
    lines = [
        '# N21 — exact marginal-calibration radii for one-step decisions', '',
        '**Separate Codex arithmetic and frozen-model checks passed; new results pending external review.**', '',
        'The 224 fixed decision-relevant contexts split into 77 with strict '
        'pointwise dominance (no belief can even tie the true-optimal action), '
        '138 with a positive finite marginal-error radius to a tie or worse '
        'preference, and 9 with radius zero. These are complete counts for '
        'this known diagnostic subset, not a prevalence estimate.', '',
        'Only 15 contexts contain any structural world where the true-inferior '
        'action scores more. Thus only those contexts admit a strictly wrong '
        'preference under ANY belief, even when marginals are unconstrained. '
        'The remaining contexts have pointwise weak or strict dominance. '
        'This is an additional limit on the statistical and scientific power '
        'of the one-step benchmark, not a neural improvement.', '',
        '| condition | fixed keys / exact reach | infinite radius | zero radius | positive finite | any strict reversal possible | minimum positive radius among strict-reversal cases | median finite radius |',
        '|---|---:|---:|---:|---:|---:|---|---|',
    ]
    for tag, s in summaries.items():
        lines.append(f"| {tag} | {s['n_contexts']} / {s['reach']} | {s['n_infinite']} | "
                     f"{s['n_zero']} | {s['n_positive_finite']} | {s['n_strict_wrong_belief_exists']} | "
                     f"{s['minimum_positive_radius_with_strict_wrong_alternative'] or 'none'} | "
                     f"{s['median_finite_radius_exact']} |")
    lines += [
        '', 'The primary is the minimum positive finite radius in the '
        'strict-reversal category, not the minimum across zero-radius ties. '
        'The unit is maximum absolute holder-probability error, not score or '
        'KL. Infinite means impossibility of a tie by pointwise dominance; it '
        'does not mean an LP ran out of range. No sampling interval applies '
        'to these exact finite-support bounds.', '',
        '## Interpretation and exact certificates', '',
        'A belief with maximum holder-marginal error strictly below the exact '
        'radius must strictly prefer the true-optimal action. At the radius '
        'a tie may occur; exceeding it does NOT imply an error. When every '
        'world weakly favors the true action, strict reversal is impossible '
        'even outside the radius, though a tie may occur. When some world '
        'favors the other action, the boundary is the infimum distance to a '
        'strict reversal, not necessarily a strict-reversal attainment.', '',
        'All 147 finite LPs have exact nonnegative primal witnesses, every '
        'dual inequality, and zero primal-dual gaps. The other 77 cases have '
        'exact integer pointwise dominance certificates. An independently '
        'written reader reconstructs the positive/negative marginal errors, '
        'normalization, action constraint, dual bounds and all aggregate '
        'fractions from the raw action and owner arrays. The nine zero radii '
        'match the nine weak N19 cases. New derivation and implementation '
        'remain pending external audit; standard duality is not claimed novel.', '',
        '## Frozen-model screen', '',
        'All 240 old N9 recipes and all 13,440 decisions on the same 224 '
        'contexts were checked without refitting. The screen uses exact '
        'radii and floating learned-Q marginals with a fixed1e-10 buffer; '
        'it additionally excludes the frozen decoder\'s numerical tie region. '
        'These floating exp/log calculations are not interval-certified. '
        'Every screen-positive decision has zero saved integer regret. '
        'Failing the screen is only failure of a sufficient condition, '
        'not a prediction of a wrong action.', '',
        '| fixed cell | joint-minus-marginal screen coverage [95% CI] |',
        '|---|---|',
    ]
    for key, c in screen['coverage_contrasts'].items():
        lines.append(f"| {key} | {c['mean']:.8f} [{c['ci95'][0]:.8f}, {c['ci95'][1]:.8f}], n=5 paired optimizer seeds |")
    lines += [
        '', 'These t95% df4 intervals cover optimizer variation ONLY on '
        'previously inspected hand groups and fixed keys. They are secondary, '
        'unadjusted diagnostics, not new chance/hand replication or a policy '
        'performance gain. Exact per-key radii and deficit fractions are '
        'separate from these intervals. All model/cell outcomes are retained.', '',
        '## Complete per-key results', '',
        '| condition / key | exact reach | pointwise minimum advantage | exact radius | strict reversal available |',
        '|---|---:|---:|---|---|',
    ]
    for tag, records in rows.items():
        for r in records:
            lines.append(f"| {tag}/{r['key_id']} | {r['reach']} | {r['min_world_advantage']} | "
                         f"{r['radius_exact'] if r['radius_exact'] is not None else 'infinite'} | "
                         f"{r['strict_wrong_belief_exists']} |")
    lines += [
        '', 'Files: PROTOCOL.md, BOUND_PENDING_EXTERNAL.md, run.py, radius_system.py, '
        'verify.py, screen.py, verify_screen.py, self_check.py, all per-key '
        'primal/dual/attaining-belief records and model-screen records. '
        'Source/input hashes were bound before calculation. Exact commands, '
        'UTC stops and per-key checkpoints are in append-only STATUS.txt and '
        'launch receipts. No new seeds, chance data, fits, games, old frozen '
        'source/data changes, commit or push.', '',
    ]
    (TASK / 'RESULTS.md').write_text('\n'.join(lines), encoding='utf-8')
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8), layout='constrained')
    labels = ['small trump', 'small NT', 'large trump', 'large NT']
    for tag, label in zip(B.TAGS, labels):
        finite = sorted(float(F(r['radius_exact'])) for r in rows[tag] if r['radius_kind'] != 'infinite')
        axes[0].step(finite, [(i+1)/len(finite) for i in range(len(finite))], where='post',
                     label=f"{label}: {len(finite)} finite, {summaries[tag]['n_infinite']} infinite")
    axes[0].set_xlabel('Exact holder-marginal error radius (converted to float)')
    axes[0].set_ylabel('Fraction of fixed finite-radius contexts')
    axes[0].set_title('Finite-context empirical CDF; no sampling CI')
    axes[0].legend(fontsize=7)
    axes[0].grid(alpha=.2)
    categories = [
        [sum(r['min_world_advantage'] > 0 for r in rows[tag]) for tag in B.TAGS],
        [sum(r['min_world_advantage'] == 0 for r in rows[tag]) for tag in B.TAGS],
        [sum(r['min_world_advantage'] < 0 for r in rows[tag]) for tag in B.TAGS],
    ]
    bottom = B.np.zeros(4)
    for values, label in zip(categories, ['Strict pointwise dominance', 'Weak pointwise dominance', 'Strict reversal available']):
        axes[1].bar(range(4), values, bottom=bottom, label=label)
        bottom += values
    axes[1].set_xticks(range(4), labels, rotation=15)
    axes[1].set_ylabel('Number of fixed decision-relevant contexts')
    axes[1].set_title('Only 15 contexts allow a strict wrong preference')
    axes[1].legend(fontsize=7)
    fig.suptitle('Exact finite decision diagnostics; no population extrapolation\nNew results pending external audit', fontsize=11)
    for ext in ('png', 'pdf'):
        fig.savefig(TASK / 'results' / f'calibration_radii.{ext}', dpi=180)
    plt.close(fig)
    save(TASK / 'results/report_manifest.json', {
        'utc': stamp(), 'report_sha256': sha(TASK / 'RESULTS.md'),
        'exact_verification_sha256': sha(TASK / 'results/verification.json'),
        'screen_verification_sha256': sha(TASK / 'results/screen_verification.json'),
        'figure_sha256': sha(TASK / 'results/calibration_radii.png'),
        'source_sha256': sha(Path(__file__))})
    print('N21 complete exact and numerical-screen report written', flush=True)


if __name__ == '__main__':
    main()
