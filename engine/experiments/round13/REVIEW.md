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

## Claude external audit — 28 November 2026

**N30: PASS-with-changes. N31: PASS-with-changes. Payoff tables: CLOSED.**

Both tasks were recomputed by readers written from scratch for this audit; no
task code was imported and no task verifier was rerun as validation. Scripts and
outputs: `AUDIT_2026-11-28/`. Full evidence: `CLAUDE_AUDIT_2026-11-28.md`.

- **N30** — every per-game record and all 13,690 per-decision records at full
  depth: weights per arm rule, ESS, max weight, systematic resampling indices,
  unique proposals and output worlds, `effective_M`, the 0.100 s CPU pilot stop,
  per-decision to per-game CPU/wall sums, the predeclared search conditions,
  the argmax-with-lowest-card tie rule, seed addresses, 10+bid/0 scoring across
  all 25 rounds and 4 seats, totals against round sums, hero = g%4, the shared
  deal seed per block, and every contrast, ratio, gate verdict, cap count and
  arm mean to 1e-7. **0 problems.** Firstness: the pre-data amendment is inside
  the freeze commit `62a7d428f`; CPU was predeclared as governing; the protocol
  is byte-identical since, so the primary rule was not reinterpreted.
  Changes: 1,806 games total (1,800 scientific), not 5,400; the primary's
  confirmation sign is decided by 6e-4; `sampler_cpu` is the outer total, which
  exceeds pilot+main on 1.8% of decisions by one 1/64 s tick.
- **N31** — all 2,048 held keys x 15 fits re-forwarded from the raw `state_dict`
  tensors with an independent forward pass, own normalisation, own tie rule and
  exact `Fraction` regret: all 30,720 choices, regrets, joint KLs and maximum
  marginal errors match, as do relevance flags, exact true action values, the
  uniform control, every cluster-robust CI and optimizer-seed interval, and the
  primary verdict. **0 problems.** The 447 excluded ids reproduce exactly and
  the five known witnesses (1477, 1965, 233, 2296, 2699) are absent from every
  split. Changes: the "per-key mixture reaches KL 0.03" claim is a
  mixture-family statement — the product family's own per-key optimum on held
  keys is 0.378 (0.255 on train), so amortisation dominates arms A and B's gap;
  the recorded 0.030 is a conservative upper bound (an independent longer fit
  reaches 0.0136); boundary-epoch selection belongs in the paper's Limitations.
- **Payoff tables** — a fresh implementation of the toy rules, the 20-byte key
  decoder, the structural-world enumeration and the fixed TA continuation,
  sharing no code with `judgement/` or any round12/round13 task module,
  re-derived **778,644 integer entries over 1,951 tables with 0 mismatches**:
  N22 all 64 contexts (113,060), N27 all 256 (463,102), N12 all 1,375 (49,126)
  and 256 sampled N31 held tables (153,356). World-hand arrays, owner matrices,
  unseen lists and action lists matched; four negative controls each detected
  their injected fault. The inherited limitation "checked by invariants, not
  re-derived from the engine" is retired.

This register clears the publication hold on N30 and N31 only. Round12 N4-N7
remain pending external review, and N18 stays held on N4.
