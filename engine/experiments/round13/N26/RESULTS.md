# N26 — independent-pilot controller: timing failure retained

**Ready for external review; all new work local. No policy-score experiment ran.**

The per-decision independent-pilot controller was frozen before new data. Both the eight-game calibration and sixteen-game independent validation gates were required. Calibration failed, even though independent validation passed. The calibration gate was not dropped retrospectively. Resource/screen/confirmation bases remain reserved and undrawn; zero policy/resource games are not a measured zero score effect.

| stage | C/B total sampler-cost ratio [95% CI] | gate passed | C-B distinct output worlds [95% CI] |
|---|---|---|---|
| calibration | 1.1362653 [0.93943761, 1.333093], n=8, paired source-game t95% | False | -4.2083333 [-6.1467112, -2.2699555], n=8, paired source-game t95% |
| validation | 1.0680649 [0.96452264, 1.1716073], n=16, paired source-game t95% | True | -3.853125 [-4.9471365, -2.7591135], n=16, paired source-game t95% |

Separate checks passed all 232 sampler decisions, 54784 pilot/main proposal worlds, 24 source-game traces and 116 first-eligible observations.

The discarded pilot is real compute included in cost. It selects main N on a separate tape; fresh main draws use fixed archived N, so its stopping rule does not inspect main worlds. Existing frozen proposal/likelihood/engine primitives are shared; density DP, scalar weights/resampling, firstness and cluster/gate paths are separate. Replaying seeds alone cannot reproduce wallclock-selected N: archive and replay the saved N and independent main tapes, as the check did. This is a costly feasibility controller, not an optimal compute allocation.

These are nominal clustered timing intervals on a single shared-load host, not machine-independent guarantees. Validation output diversity is lower for C, but that is not posterior accuracy, unseen-mode coverage or policy-score loss. Sampler-time matching says nothing automatic about whole-game time/search/active counts. The primary game-score contrast is unrun, not null/equivalent. No claim of network, nonlinear, human or52-card optimality benefit is made.

Every missing snapshot, pilot cap/fallback/reset flag, raw pilot/main proposal/log-density/weight array, offset/index, timing phase, snapshot and source hash remains available. Fresh bases2430M/2440M were consumed for snapshots;2490M/2450M/2460M are undrawn reservations. N27 selector2470M/2480M are reserved for the next task. No grid/window/count/budget was widened. Full exact commands and absolute cuts are append-only in STATUS. No old source/core/policy/N0/model edit, commit or push.

The conditional independence argument assumes independent ideal RNG streams and frozen proposal parameters. The expensive pilot is discarded and fully charged. No seed-only deterministic wallclock-policy reproducibility or unbiased finite-SIR claim follows. Game policy/runner modules remain code-only because the required gate prohibited all policy games.


## Claude external audit (2026-11-27)

PASS. Clock is wall. Calibration fails under every ratio statistic. Host contention gave small samples (median C 48 proposals). Pilot is ~half of each decision's cost and equal by construction. Zero policy games: scope failure, not a score null.

Full evidence: root CLAUDE_AUDIT_2026-11-27.md; auditor scripts in round13/AUDIT_2026-11-27/. Where this note conflicts with text above, this note governs.
