# Round13 review register

## Codex separate checks — 23 November 2026

R0, N20, N21, N22 and N24: **ready-for-review**. Separate implementation and
arithmetic checks passed as detailed in CODEX_REVIEW_2026-11-23.md and task
RESULTS. N24 is a qualified numerical null with all optimizer flags retained;
R0 confirms N14's scope failure. New results remain local.

This register contains no new Claude external verdict. N17/N19's prior reports
are preserved; N20 adds missing exact global-optimality dual certificates
without changing their numerical bounds. M20/M21 remain pending external audit.

## Claude external

Awaiting review of the new batch. See HANDOFF_CODEX_20261123.md for audit order
and the older N4/N5/N6/N7 backlog. No publication hold is cleared by this file.

## Codex separate checks — N25/N23 continuation
2026-11-23T20:37:28.336171+00:00 N25ready-for-review: all19relevant/64fixed contexts certified;45indifferent
separate,all64entropy/exactmoment readers pass. New proof pending external.
N23ready-for-review as diagnostic study: Calibration selected C M=128. Independent equal-sampler-time gate=False; C/B ratio 0.65703356 [0.35266514, 0.96140199], n=8 paired source games, t95%df7. Primary distinct-output-world C-B -3.40625 [-4.1823283, -2.6301717], n=8 paired source games, t95%df7. Interpret as equal-time only if that independent gate passes; otherwise unequal-time diagnostic. No game-score gain tested.
All583arm decisions/161856proposals
and16source-game firstness replays pass. New scientific scope
is local; no Claude external verdict is implied. Engine 283 passed, 1 skipped in 57.94s; wall 59.5324864s.

## Codex separate checks — N26/N27
2026-11-23T23:02:16.497512+00:00 N26 ready-for-review as failed timing gate / no-games scope failure.
Calibration failed (1.1362653 [0.93943761, 1.333093], n=8, paired source-game t95%); independent validation passed (1.0680649 [0.96452264, 1.1716073], n=16, paired source-game t95%). Both were required, so no resource or policy games ran. N27 ready-for-review: All 256 fresh selected keys completed: 103 decision-relevant, 153 indifferent, 100 certified safe, 3 certified ideal-inferior preferences and 0 uncertified. Numerical wrong choices: 3. No external verdict implied. Full gate
283 passed, 1 skipped in 95.33s (0:01:35), wall99.6754286s; standalone scientific checks separate. See HANDOFF_N26_N27.md.

## Codex separate checks — N28/N29
2026-11-23T23:47:05.195432+00:00 N28/N29 ready-for-review; new science local pending external. N28: calibration CPU C/B 1.0325167 [0.92374547, 1.1412878], n=8, paired source-game t95%, gate=True, wall C/B 1.0634917 [0.83792684, 1.2890565], n=8, paired source-game t95%; validation CPU C/B 1.0330655 [0.9466582, 1.1194728], n=16, paired source-game t95%, gate=True, wall C/B 1.0726605 [0.93523383, 1.2100872], n=16, paired source-game t95%. N29: 2/3 known witnesses have a finite unary-product repair in the fixed grid; 3/3 have an exact-marginal-preserving joint-mixture repair. Full engine 283 passed, 1 skipped in 71.68s (0:01:11),wall73.8441246s. No external verdict implied.

## Claude external — 2026-11-27 (continuation)
Round13 audit complete: N27, N20, N25, N29, N23, N26, N28, N21, N24 and R0 all PASS (N20 and N26 clean, the rest with documentation changes, appended to each RESULTS.md as "Claude external audit (2026-11-27)"). N22 passed in the first session. Proof verdicts are recorded in engine/math/NOTES.md for M20–M24. Evidence and auditor scripts: root CLAUDE_AUDIT_2026-11-27.md and round13/AUDIT_2026-11-27/.
