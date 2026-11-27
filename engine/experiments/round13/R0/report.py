import json
from pathlib import Path

TASK = Path(__file__).resolve().parent
ROUND12 = TASK.parents[1] / 'round12'


def interval(c):
    return f"{c['mean']:.8f} [{c['ci95'][0]:.8f}, {c['ci95'][1]:.8f}], n={c['n']}"


def main():
    receipt = json.loads((TASK / 'results/complete.json').read_text())
    verification = json.loads((TASK / 'results/verification.json').read_text())
    assert verification['all_forward_gate_held_CIs_pass']
    gates = json.loads((ROUND12 / 'N14/results/gates.json').read_text())
    held = json.loads((ROUND12 / 'N14/results/held_report.json').read_text())
    lines = [
        '# R0 — full read-only verification of completed N14', '',
        'All 34,656 contexts, 20 fits, 480 candidate selections, deployment '
        'gates and held confidence intervals pass the frozen separately '
        'written reader. The primary pair gate remains failed and there '
        'are zero scientific games. No game effect was measured.', '',
        '| arm | changed / 768 fixtures | conditional activation fraction [95% Hoeffding] | independent safeguard score minus TA+ [95% CI] | held score minus TA+ [95% CI] |',
        '|---|---:|---:|---|---|',
    ]
    for arm in ('hard', 'set', 'mse', 'direct'):
        g = gates['arms'][arm]
        a = g['activation']
        rate = a['rate']
        lines.append(f"| {arm} | {a['changed']} / 768 | "
                     f"{rate['mean']:.6f} [{rate['ci95'][0]:.6f}, {rate['ci95'][1]:.6f}] | "
                     f"{interval(g['independent_safeguard_minus_baseline'])} | "
                     f"{interval(held['arms'][arm]['score_minus_baseline'])} |")
    lines += [
        '', 'Score CIs are paired, conditional on the frozen ensembles, with '
        '3,072 contexts and 96 seat/round strata per group. Activation is '
        'frequency in conditional active-context fixtures, not natural game '
        'frequency. The held diagnostic is not a substitute for the unrun '
        'full-game primary; all secondary/null/adverse outcomes are retained.', '',
        'The adapter leaves input paths unchanged and redirects only the '
        'reader progress, final receipt and STATUS messages into R0. All '
        'round12 files stayed read-only. It deterministically replays the '
        'original RNG prefixes/tapes; the original protocol shorthand '
        '"no RNG" meant no new randomized experiment and was inaccurate '
        'literally. The clarification is logged without editing that protocol.', '',
        'The reader independently implements public transitions and neural '
        'forwards but shares the declared fixed policy definitions. This is '
        'a separate Codex implementation check, not a new independent '
        'investigator or Claude external validation. Source/input binding '
        'and exact command/deadline are in results/binding.json and STATUS.txt. '
        'No data, model, count, seed, gate or outcome was changed; no new '
        'fit, simulation dataset, game or publication was made.', '',
    ]
    (TASK / 'RESULTS.md').write_text('\n'.join(lines), encoding='utf-8')
    print('R0 complete read-only review report written', flush=True)


if __name__ == '__main__':
    main()
