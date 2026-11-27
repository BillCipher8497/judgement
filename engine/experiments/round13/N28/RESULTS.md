# N28 — CPU-budget feasibility, not wallclock matching

**Separate checks passed; new work local pending external review. No policy games.**

| stage | CPU C/B [95% CI] | CPU gate | wall C/B [95% CI] | C-B distinct output worlds [95% CI] |
|---|---|---|---|---|
| calibration | 1.0325167 [0.92374547, 1.1412878], n=8, paired source-game t95% | True | 1.0634917 [0.83792684, 1.2890565], n=8, paired source-game t95% | -2.36875 [-3.6742621, -1.0632379], n=8, paired source-game t95% |
| validation | 1.0330655 [0.9466582, 1.1194728], n=16, paired source-game t95% | True | 1.0726605 [0.93523383, 1.2100872], n=16, paired source-game t95% | -1.771875 [-2.3881681, -1.1555819], n=16, paired source-game t95% |

All 224 decision records, 440416 pilot/main worlds, 24 baseline game traces and 112 first-eligible observations passed the frozen independent raw/firstness reader through an output-only N28 adapter. A separate scalar path verifies every wall-time CI and clock/address unit. Legacy game-gate output is explicitly renamed CPU-gates and authorizes NO games.

Process CPU is the new estimand; walltime is reported separately, never relabeled. Frozen models load outside per-decision clocks; pilot/main inference, setup, proposals, likelihood, normalization and SIR are charged. Main N is chosen on discarded independent pilot tapes. Finite SIR is not unbiased/iid exact posterior sampling. Both arms are the same declared bid-L target via proper L/q correction for C. Nominal clustered t intervals on one shared-load host are not machine-independent guarantees or arbitrary load-dependence confidence coverage.

No original N26 wallclock failure or reservation was edited. CPU success, if any, is not wallclock success, policy-score improvement, posterior accuracy or missing-mode coverage. A future game study requires its own explicit estimand/protocol/fresh seeds. All caps/nulls/missingness/raw/hash/phase records remain. Fresh2530M/2540M roots were collisionchecked before draws. No core/existing policy/model/N0/dependency edit, commit or push.


## Claude external audit (2026-11-27)

PASS-with-changes. CPU (process_time) governs and is robust across ratio statistics (pooled 1.037/1.026, geometric 1.025/1.022). Disclosures: process_time steps in 1/64 s on this host (0.100 s pilot ~7 ticks); median wall/CPU ~7-12; pilot ~half of cost and equal by construction; MAIN-PHASE-ONLY CPU C/B 1.070 [0.815, 1.326] and 1.082 [0.906, 1.259] would fail the CI rule; both stages fail N26's wall rule. 'CPU-matched, not wall-matched' is the only correct description. Legacy 'games gate=True' means CPU gates passed and authorized NO games.

Full evidence: root CLAUDE_AUDIT_2026-11-27.md; auditor scripts in round13/AUDIT_2026-11-27/. Where this note conflicts with text above, this note governs.
