Current 2026-11-28 (Claude, continuation): **N30 and N31 EXTERNALLY VALIDATED** (PASS-with-changes), and the **payoff tables are CLOSED**. Both tasks were recomputed by readers written from scratch — for N30 every per-game record and all 13,690 per-decision records at full depth; for N31 all 2,048 held keys x 15 fits re-forwarded from the raw weights with exact Fraction regret — with 0 problems each. Firstness holds in both: N30's pre-data amendment is inside the freeze commit 62a7d428f, and N31's pre-fit correction b22000c33 precedes the earliest fit. Changes required: N30's "5,400 games" is really 1,806 (1,800 scientific), and the primary's confirmation sign is boundary-decided (-0.0006); N31's "per-key mixture reaches KL 0.03" is a mixture-family statement, while the product family's own per-key optimum on held keys is 0.378, so amortisation accounts for most of arms A and B's gap. Separately, a fresh implementation of the toy rules, the key decoder, the world enumeration and the fixed TA continuation — sharing no code with the engine or any task module — re-derived **778,644 integer payoff entries across 1,951 tables (N22 all 64, N27 all 256, N12 all 1,375, N31 256 sampled) with 0 mismatches**, retiring the standing limitation that the tables had only ever been checked by invariants. Engine suite 283 passed, 1 skipped (36.57s). See CLAUDE_AUDIT_2026-11-28.md. Earlier header lines are historical.

Current 2026-11-27 (Claude, continuation): **round13 external audit COMPLETE.** Every task R0, N20–N29 independently recomputed (own readers, exact arithmetic) and passed; most with documentation changes now appended to each RESULTS.md. Proofs: M20/M22/M24 VALIDATED-with-changes, M21 witnesses verified, M23 VALIDATED. Key qualifications: N29's joint repair succeeds at a non-identity grid point in 1/3 (2/3 only at lambda=1); N21 key 161 has radius 0 with strict reversal; N28 is CPU-matched only. See CLAUDE_AUDIT_2026-11-27.md. N30 protocol written (CPU-budgeted policy games). Earlier header lines are historical.

Current 2026-11-27 (Claude, partial session): round13 is now IN GIT, commit 42fc6f3d6 — 4,935 files that had been untracked only. External audit reached N22 only before the owner stopped work. **N22 PASS**: all four positive witnesses replay exactly with zero marginal mismatches (regrets 60/31, 6/13, 341/67, 473/67), all 25 maximum-margin LPs verified with exact primal/dual feasibility and zero duality gap, counts 19 decision-relevant / 45 all-tied reproduced, selector confirmed frozen before values, and 113,060 integer payoff entries pass six structural invariants with 0 violations. The one-step/multi-step boundary is real. Every OTHER task — N27, N20, N25/M24, N29, N23, N26, N28, N21, N24, R0 — remains ready-for-review and unaudited; N27 was in progress when work stopped and has no verdict. See CLAUDE_AUDIT_2026-11-27.md. Nothing pushed. Paragraphs below are dated historical checkpoints.

# Round 13 — post-audit ML continuation (2026-11-20/21 ET)

Opened after the Claude external audit of 2026-11-20 cleared N9, N10, N12,
N13/M18, N15/M19 and N11/M17 (see CLAUDE_AUDIT_2026-11-20.md at the repo root).
Round 12 stays frozen: its sources, seeds, datasets and models are not edited
here, and round13 writes only under its own task folders.

Same protocol as round12: one folder per task, PROTOCOL.md predeclared before
compute, append-only STATUS.txt, results/, then a separately written
verification. One Judgement compute worker per machine. Fresh absolute stops
recorded before any long run; expired deadlines never carry over. Every
empirical number keeps its n and 95% CI, and exact enumerations, optimizer-seed
intervals and paired-game intervals stay strictly distinct.

## Current

**N28/N29 complete (2026-11-23T23:47:05.195432+00:00), all new scope local pending external.** CPU timing and targeted family/objective controls; read HANDOFF_N28_N29.md first. No policy games or neural training. Engine 283 passed, 1 skipped in 71.68s (0:01:11),wall73.8441246s. Earlier checkpoints are historical.

**N26/N27 complete (2026-11-23T23:02:16.497512+00:00), all new scope local pending external.** N26: Calibration failed (1.1362653 [0.93943761, 1.333093], n=8, paired source-game t95%); independent validation passed (1.0680649 [0.96452264, 1.1716073], n=16, paired source-game t95%). Both were required, so no resource or policy games ran. N27: All 256 fresh selected keys completed: 103 decision-relevant, 153 indifferent, 100 certified safe, 3 certified ideal-inferior preferences and 0 uncertified. Numerical wrong choices: 3. Tests: 283 passed, 1 skipped in 95.33s (0:01:35), wall99.6754286s. Read HANDOFF_N26_N27.md first; earlier blocks are historical checkpoints.

**N25/N23 continuation complete (2026-11-23T20:37:28.336171+00:00).** N25 certifies all19 relevant ideal maximum-entropy decisions; N23: Calibration selected C M=128. Independent equal-sampler-time gate=False; C/B ratio 0.65703356 [0.35266514, 0.96140199], n=8 paired source games, t95%df7. Primary distinct-output-world C-B -3.40625 [-4.1823283, -2.6301717], n=8 paired source games, t95%df7. Interpret as equal-time only if that independent gate passes; otherwise unequal-time diagnostic. No game-score gain tested. Separate checks pass; all new work local pending external. Fresh engine 283 passed, 1 skipped in 57.94s; wall 59.5324864s.

**Earlier 23 November batch — historical checkpoint, local pending external audit.**
R0 replayed N14 completely without modifying its science; original gate failure
and zero games stand. N20 now supplies exact primal-dual optimality certificates
for all 448 N19 endpoints, with no changed values. N21 certifies all 224
calibration radii and exposes limited benchmark power: only 15 contexts allow
strict reversal under any structural belief. N22 finds four exact action
witnesses at three multi-step fixed-private-TA contexts. N24's numerical product
oracle still has zero measured action regret, with every optimizer flag kept;
it is not an exact optimizer theorem. New prospective N25 and N23 remain
unrun. Fresh suite: 283 passed, 1 skipped, 93.60s pytest / 95.7528723s wall.
All new work stays local/uncommitted pending external review. The older N17
phrase "exact projection" below means numerical fitting on exact finite tables;
N20 separately supplies exact global certificates for N19's LP bounds.
See CODEX_REVIEW_2026-11-23.md and HANDOFF_CODEX_20261123.md.

**2026-11-21T03:20Z** — N17 and N19 complete and separately verified. N19
explains N17's zero structurally: the card-holder marginals identify the
one-step decision. N18 predeclared, with no data or seeds. N14 (round12)
finished in its final window: primary gate failed, zero games, a scope failure
rather than a zero effect.

| id | task | status | notes |
|---|---|---|---|
| N17 | Decision-relevant misspecification: stratify exact contexts by true action-value spread, then measure regret of the exact conditional-product projection where actions genuinely differ. | **complete, verified** | Projection regret exactly 0 on all 224 S+ contexts, all four conditions, all three spread bands. Uniform-belief control positive on the same keys in three conditions (100/317, 4/47, 11/205), so the measurement is not vacuous; S2R4n2_t0 has no power and its zero is reported as uninformative. Second independent reader revalidates all 1375 keys; choice and zero regret stable under tighter refit and theta rescaled 0.1x-10x. Exact enumeration, no sampling CI, no RNG/seeds/games. Answers the selection objection to the paper's thesis. |
| N18 | Equal-wallclock belief-in-search, closing the hole Claude's audit left open in N4: fixed-K only, with equal-wallclock and SIR reset/ESS diagnostics missing. | **pilot complete, predeclared calibration FAILED** | The fixed power-of-two grid brackets the target but steps over it (M=512 ratio 0.7677 [0.6855, 0.8498]; M=1024 1.2988 [1.1343, 1.4633], n=6 paired pilot blocks, t95 df5), so no grid point lies in the predeclared [0.90, 1.10] window. Peq ran no games; 2320M/2330M undrawn. Grid and window NOT widened post hoc. Pilot finding: at the same M=256, B16 costs **1.8687 [1.6837, 2.0537]** times P16's sampler time, so N4's equal-K design gave the net arm about half the compute -- a handicap, not a favour. Full per-decision ESS/unique logs now saved: B16 itself degenerates (ESS<4 on 2.4% of decisions, as few as 2 distinct worlds of 16). ESS is vacuous for weight-1 P arms, so the C-arm part of the hole is STILL OPEN. |

| N19 | Does matching the card-holder marginals already pin the decision? Bound the action-value difference over the whole marginal-consistent polytope, with no family restriction, and certify the sign exactly. | **complete, verified** | **Zero of 224 decision-relevant contexts admit a marginal-consistent belief that strictly prefers the inferior action**; 215 are strictly identified and 9 reach exact indifference, where the tie rule decides (bounded at 48/77, 910/317, 12/47, 66/205). Exact LP bounds with exact rational vertex certificates; no floating LP status accepted as a certificate. Independently written verifier rebuilds the constraints, re-checks all 448 endpoint certificates, and confirms N17's projection lies inside every interval. Explains N17 and M19: the product family's KL error lives in directions the decision does not read. |

## Publication status

N17, N19, the round13 board and `CLAUDE_AUDIT_2026-11-20.md` are published on
`origin/main`. **N18 is held local**: its RESULTS quotes N4's primary interval
to interpret the compute asymmetry, and N4 is still pending external review, so
publishing N18 as written would publish a pending-audit number. It can go public
once N4 clears, or with that quotation replaced by a reference.

## Seed namespaces

- N17 and N19 reserve **none**: it is exact deterministic arithmetic over already-frozen
  round12 arrays, with no RNG anywhere, so no collision check is required.
- N18 reserves `2310000000` pilot (consumed), `2320000000` screen and
  `2330000000` confirmation (both **undrawn**), domain `0x4e42`. Its preflight
  first **failed**: 2280000000 and 2290000000 are already reserved by
  round12/N16, and 2340000000 occurs in seven older files. The replacements
  pass with 0 collisions against 491,930 recorded addresses and 2,481,612
  recorded derived states. No N16 reservation was taken or edited.

## 23 November continuation

| id | task | status | notes |
|---|---|---|---|
| R0 | Read-only full N14 context/model/gate verification | **validated (Claude 27Nov, with changes)** | All 34,656 contexts, 20 fits, 480 candidates pass. Original seeded tapes replayed; no new seeds/fits/games or round12 writes. N14 scope failure retained. |
| N20 | Exact primal-dual optimality audit of all N19 endpoints | **validated (Claude 27Nov)** | All 448 endpoint dual/primal/zero-gap certificates and all old vertices pass separate exact readers; values unchanged. |
| N21 | Decision-safe holder-marginal calibration radius | **validated (Claude 27Nov, with changes)** | All 224 exact bounds checked: 77 infinite, 9 zero, 138 positive finite; only 15 allow any strict reversal. All 13,440 old-model screen cases and 24 optimizer-only CIs separately checked; all nulls retained. |
| N22 | Multi-step correlation question under fixed private TA continuation | **validated (Claude 27Nov)** | All 64 reach supports / 113,060 payoffs / 25 margin LPs separately checked. Four positive action witnesses at three contexts, 19 relevant / 45 indifferent; exact finite existence, not neural/product failure. |
| N24 | Numerical product oracle on all N22 contexts | **validated (Claude 27Nov, with changes)** | All 128 fits independently forwarded: zero true regret on 19 relevant contexts. Per procedure: 16 solver failures, 24 residual flags, 6 ambiguous margins. Larger cap nonbinding; no ideal projection theorem. |
| N25 | Certify numerical product-oracle optimization-to-decision error | **validated (Claude 27Nov, with changes)** | All 19 relevant of64fixed contexts certified via exact feasible entropy / directed bounds / Pinsker;45indifferent separate,13Pfallbacks. Separate75digit reader passed all64; proof pending external, N24 flags unchanged. No new seeds/refits. |
| N23 | Equal-time sampler calibration with corrected-proposal diagnostics | **validated as diagnostic (Claude 27Nov, with changes)** | Calibration selected C M=128. Independent equal-sampler-time gate=False; C/B ratio 0.65703356 [0.35266514, 0.96140199], n=8 paired source games, t95%df7. Primary distinct-output-world C-B -3.40625 [-4.1823283, -2.6301717], n=8 paired source games, t95%df7. Interpret as equal-time only if that independent gate passes; otherwise unequal-time diagnostic. No game-score gain tested. Separate full density/SIR/cluster and source firstness replays pass; all local. |
| N26 | Paired policy games after reviewed same-target calibration | **validated as scope failure (Claude 27Nov)** | Independent-pilot controller: calibration failed 1.1363[0.9394,1.3331],n8; validation passed1.0681[0.9645,1.1716],n16,95%t CIs. BOTH required, so zero resource/policy games; scope failure, not score-null. Separate232decisions/54784worlds/24source-game/116snapshot checks pass; all local. |
| N27 | Broader powered ideal-product-oracle diagnostic population | **validated (Claude 27Nov, with changes)** | All 256 fresh selected keys completed: 103 decision-relevant, 153 indifferent, 100 certified safe, 3 certified ideal-inferior preferences and 0 uncertified. Numerical wrong choices: 3. All separate checks pass; exact fixed toy subsets, no population/hand inference; new results pending external. |
| N28 | New compute-budget/controller protocol before policy games | **validated, CPU-only (Claude 27Nov, with changes)** | calibration CPU C/B 1.0325167 [0.92374547, 1.1412878], n=8, paired source-game t95%, gate=True, wall C/B 1.0634917 [0.83792684, 1.2890565], n=8, paired source-game t95%; validation CPU C/B 1.0330655 [0.9466582, 1.1194728], n=16, paired source-game t95%, gate=True, wall C/B 1.0726605 [0.93523383, 1.2100872], n=16, paired source-game t95%. CPU not wall; no games. All separate raw/firstness/CIs pass; localpendingexternal. |
| N29 | Resolve/certify powered decision cases before neural training | **validated, headline qualified (Claude 27Nov)** | 2/3 known witnesses have a finite unary-product repair in the fixed grid; 3/3 have an exact-marginal-preserving joint-mixture repair. All candidates independently checked; known oracle cases, no learning/validation claim. Localpendingexternal. |
| N30 | Equal-CPU policy games (B, C, P) under the N28 CPU controller | **validated (Claude 28Nov, with changes)** | Predeclared, sources committed 62a7d428f before any draw; 300+300 three-arm blocks; CPU-matched at game level in both stages (C/B 1.021). Primary C-B: screen -0.297 [-0.851,+0.258], confirmation -0.560 [-1.119,-0.0006] -> **no replicated difference**. Secondary P-C replicated >0 (weak, uncorrected); P-B not replicated. Independent reader: 0 problems. External audit: all 13,690 per-decision records re-read, 0 problems; 1,806 games total (not 5,400); confirmation sign boundary-decided. |
| N31 | Matched learner objective/family controls (A product+marginal CE / B product+joint NLL / C 4-mixture+joint NLL), NT multi-step, held own hands | **validated (Claude 28Nov, with changes)** | Sources b3fa6acf1 + pre-fit fix b22000c33 before any fit. Primary C-A regret: screen -0.0163 [-0.0424,+0.0098], confirmation -0.0325 [-0.0589,-0.0062] -> **no replicated difference**. Learners 5-10x ideal-product regret (0.086-0.119 vs 0.011/0.018); all fits at boundary epoch 40. External audit: all 2,048 held keys x 15 fits re-forwarded from raw weights, 0 problems; 447 excluded ids and 5 known witnesses confirmed absent; held per-key product optimum is 0.378, so amortisation dominates arms A/B's gap. |
| N32 | Is N31's learner gap a training-budget artifact? Extended {40, 160, 640} epoch grid, fresh splits and held keys, with each learner's own per-key family optimum measured as the floor | **predeclared, no data, no seeds drawn** | PROTOCOL.md written 2026-11-28 before any draw. Collision check PASSED: bases 2600000000 (splits) and 2610000000 (optimizer), domain 0x4E60, 0 collisions against 3,159,477 recorded states and 0 integer-token hits; 15 roots and 90 states reserved, UNDRAWN. Primary: the amortisation gap G = held joint KL(P||learner) - held joint KL(P||per-key optimum of the same family), contrast G(640) - G(40) for arm C, with a predeclared 0.10 nat closure threshold and a 0.25 nat structural threshold fixed before data. Not an extension of N31: N31's grid, models and numbers are untouched. **No hard stop recorded, so no compute may start.** |
