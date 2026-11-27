# R0 — full read-only verification of completed N14

All 34,656 contexts, 20 fits, 480 candidate selections, deployment gates and held confidence intervals pass the frozen separately written reader. The primary pair gate remains failed and there are zero scientific games. No game effect was measured.

| arm | changed / 768 fixtures | conditional activation fraction [95% Hoeffding] | independent safeguard score minus TA+ [95% CI] | held score minus TA+ [95% CI] |
|---|---:|---:|---|---|
| hard | 432 / 768 | 0.562500 [0.513494, 0.611506] | -0.38509115 [-0.49700516, -0.27317713], n=3072 | -0.34375000 [-0.45582189, -0.23167811], n=3072 |
| set | 18 / 768 | 0.023438 [0.000000, 0.072444] | -0.01074219 [-0.03531175, 0.01382738], n=3072 | -0.01725260 [-0.03741813, 0.00291293], n=3072 |
| mse | 4 / 768 | 0.005208 [0.000000, 0.054215] | -0.01692708 [-0.03383131, -0.00002285], n=3072 | -0.00423177 [-0.01252589, 0.00406235], n=3072 |
| direct | 4 / 768 | 0.005208 [0.000000, 0.054215] | -0.00032552 [-0.01469136, 0.01404031], n=3072 | 0.00488281 [-0.00468732, 0.01445295], n=3072 |

Score CIs are paired, conditional on the frozen ensembles, with 3,072 contexts and 96 seat/round strata per group. Activation is frequency in conditional active-context fixtures, not natural game frequency. The held diagnostic is not a substitute for the unrun full-game primary; all secondary/null/adverse outcomes are retained.

The adapter leaves input paths unchanged and redirects only the reader progress, final receipt and STATUS messages into R0. All round12 files stayed read-only. It deterministically replays the original RNG prefixes/tapes; the original protocol shorthand "no RNG" meant no new randomized experiment and was inaccurate literally. The clarification is logged without editing that protocol.

The reader independently implements public transitions and neural forwards but shares the declared fixed policy definitions. This is a separate Codex implementation check, not a new independent investigator or Claude external validation. Source/input binding and exact command/deadline are in results/binding.json and STATUS.txt. No data, model, count, seed, gate or outcome was changed; no new fit, simulation dataset, game or publication was made.


## Claude external audit (2026-11-27)

PASS-with-changes. 34,656 contexts / 20 fits / 480 candidates, gates and N14's zero games reproduced; all 542 data hashes match. R0 wrote one gitignored bytecode file round12/N14/__pycache__/verify.cpython-312.pyc, so 'all round12 files read-only' needs that qualification; N14 results are untracked, so the claim rests on file times and hashes. Future replays: python -B.

Full evidence: root CLAUDE_AUDIT_2026-11-27.md; auditor scripts in round13/AUDIT_2026-11-27/. Where this note conflicts with text above, this note governs.
