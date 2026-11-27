# Claude external audit — 2026-11-27 (first session partial; completed in the continuation below)

Session scope was two jobs: get round13 into git, then externally audit it. The
first is done. The audit reached **N22 only** before the owner stopped work.
This file records exactly what was verified and what was not. Nothing here
clears any other task.

| task | verdict |
|---|---|
| N22 | **PASS** — fully verified, see below |
| N27, N20, N25/M24, N29, N23, N26, N28, N21, N24, R0 | **NOT AUDITED THIS SESSION.** Their own "ready-for-review / pending external audit" labels stand unchanged. |

The engine suite was not re-run in this session; the last recorded gate is
Codex's 283 passed, 1 skipped (71.68s, wall 73.8441246s).

---

## T0 — round13 committed before evaluation

`42fc6f3d6` commits round13 locally and unaudited, so five days of work stopped
living only as untracked files in a OneDrive folder: 4,935 files on disk against
103 tracked beforehand.

Round13 is small enough to commit whole — **45.3 MB over 4,843 staged files**,
largest file 2.26 MB (`N27/results/population.json`), and it contains **no
model-weight or data-cache directories at all**. Its 1,359 `.npz` files are
11.3 MB of exact result arrays, not caches, so they went in rather than being
filtered out.

Deliberately excluded, following the convention earlier rounds set:

- round12's untracked bulk: **4.5 GB over 31,886 files**, of which 4.3 GB is
  `.npz` model weights and per-block caches. Earlier sessions held these out of
  git on purpose; that decision stands.
- `Video Explanations/`: **2.1 GB of mp4** the owner produced. Media, not a
  research record.
- `__pycache__`, already ignored.

Also committed: the four root `CODEX_REVIEW` packets, the owner's executive
summary in both formats, the M20–M24 entries in `engine/math/NOTES.md`, the
updated logbook and both AGENTS copies.

---

## N22 — PASS

This was the load-bearing item: the claim that first-order holder marginals,
which N19 showed identify the one-step decision, stop identifying it once the
hero keeps further private choices. Three of 19 decision-relevant contexts are
reported to admit an exact-marginal-consistent belief that uniquely selects a
truly inferior action.

**It holds.** Every check below was done with readers I wrote against the saved
exports in exact rational arithmetic, importing none of N22's code.

### The four positive witnesses replay exactly

For each witness I recomputed, from `worlds`, `owners`, `world_action_scores`
and `posterior_indices` alone: the true action values (uniform on the reaching
posterior), the alternative belief's action values, its card-holder marginals,
the uniqueness and strictness of its preference, and the regret.

| witness | true values | alt values | marginal mismatches | uniquely+strictly prefers | truly inferior | regret | margin |
|---|---|---|---:|---|---|---|---|
| t-1 / 1477 / a1 (card 5) | 10, 250/31, 10 | 100/31, 10, 100/31 | **0** | yes | yes | **60/31** | 210/31 |
| t-1 / 1965 / a0 (card 2) | 124/13, 10, 10 | 126/13, 94/13, 94/13 | **0** | yes | yes | **6/13** | 32/13 |
| t0 / 3825 / a0 (card 2) | 264/67, 605/67, 132/67 | 528/67, 517/67, 517/67 | **0** | yes | yes | **341/67** | 11/67 |
| t0 / 3825 / a2 (card 10) | 264/67, 605/67, 132/67 | 33/67, 385/67, 11 | **0** | yes | yes | **473/67** | 352/67 |

All four: alternative belief non-negative and summing to exactly 1; **zero**
marginal mismatches against the true posterior across every (card, owner) pair;
strict and unique preference for the inferior action; and every regret and
margin matching the reported exact rational to the last digit. The three
headline regrets 60/31, 341/67 and 473/67 are confirmed.

### All 25 maximum-margin LPs carry genuine primal/dual certificates

I re-derived the LP from its formulation rather than importing it: variables
`[q, m, slacks] >= 0`, equality rows `[ones] + 3U` holder-indicator rows
`+ (A-1)` margin rows, minimising `-m`. For each of the 25 I rebuilt the system
from the context arrays, reconstructed the primal from the saved support, and
checked the dual as `max b'y s.t. A'y <= c`.

**25 checked, 0 failures.** Every one: primal non-negative and exactly feasible
on all rows, dual exactly feasible, and **zero duality gap** (`b'y == c'x` as
exact rationals). Reported margins all match. The classification splits cleanly
into 4 strict-inferior-winner LPs (the witnesses, across 3 contexts), 9 top
ties and 12 excluded-from-top — consistent with the reported counts of 1 strict
context in t0 and 2 in t-1.

### Counts and selector

Recomputing true action values for all 64 contexts from `Q` and `posterior`
gives **exactly** the reported split: 32 contexts per condition, reach 929 and
983, **19 decision-relevant** (11 + 8) and **45 all-tied** (21 + 24).

The selector was **frozen before any value existed**, and the append-only STATUS
shows it: predeclaration at 17:43:58Z, source/raw-input hash freeze with the
fixed 64 IDs at 17:44:14Z, first context table at 17:44:29Z — fifteen seconds
later. The rule is deterministic with no RNG: `np.linspace` over N11's frozen
256-key list, 8 per actor per condition. I confirmed the 32 selected indices per
condition are a subset of N11's list, sorted, 8 per actor, and that the 4 pilot
indices are the first of each actor and sit **inside** the fixed 64 rather than
being extra trials.

### Structural invariants on the payoff tables

Across **all 113,060 integer world/action entries**: every score is exactly 0
or `hit` (= 10 + bid), as exact-bid scoring requires; the hero's own hand is
identical in every world of a context; legal actions are a subset of that hand;
the `owners` encoding agrees with the `hands` allocation on sampled worlds;
every world is a partition of the 12 cards; posterior indices are in range and
duplicate-free. **0 violations.**

### Audit scope limit

I verified everything downstream of the integer payoff tables, and checked those
tables against the structural invariants above, but I did **not** re-derive them
from the engine's own rollout. That replay — all 113,060 values with separate
legal/winner/score transitions — is Codex's, not mine. Given six independent
invariants hold without exception and all four witnesses and 25 duality
certificates are exact, I am satisfied the tables are genuine, and I record the
dependency rather than implying I reproduced it.

### What N22 does and does not establish

It establishes that marginal identification does not extend to this fixed
private multi-step continuation: a belief with exactly correct first-order
marginals can strictly and uniquely prefer a genuinely worse card. The
one-step / multi-step boundary is real, and the paper may lean on it.

It does not show that the conditional-product I-projection fails here, that any
particular network can represent these beliefs, or that a correlation-aware
student plays better. The continuation is fixed private TA, not an optimal
belief-adaptive best response, not PIMC/MaxN. 64 contexts chosen from a known
diagnostic subset are not a prevalence estimate, and nothing extrapolates to
52 cards.

---

## Where this stopped

The owner stopped work during N27. I had read its RESULTS and its certification
logic and inspected the certificate schema, but had **not** completed any
independent recomputation, so N27 gets no verdict. Its three certified
ideal-inferior preferences, the 103/256 decision-relevant split and the 0
uncertified count are **unverified by me**.

Nothing was pushed. No seeds were consumed, no games run, no model refit, no
frozen source, dataset or model touched, and no "pending external audit" label
removed anywhere except where this file records an actual verdict — which is
N22 only.

Remaining audit order, unchanged from the brief: N27, N20, N25/M24, N29, then
N23/N26/N28 timing semantics, then N21/N24/R0 counts and flags.

---

# Continuation — 2026-11-27 (Claude, second session): the rest of round13

Same method as N22. For each task, an independent reader written from scratch over the saved arrays and certificates, importing none of the task's code: exact `Fraction` arithmetic, or big-integer exp/ln enclosures where the claim is a certificate. No task verifier was rerun as validation. No simulations, refits or seeds. Auditor scripts and outputs are in the session scratchpad (`aud20`, `aud25`, `aud27`, `aud29`, `audtime`, `aud_counts`). No project file was modified by the auditors.

| task | verdict | proof |
|---|---|---|
| N27 | **PASS-with-changes** | M23 **VALIDATED** |
| N20 | **PASS** | — |
| N25 | **PASS-with-changes** | M22 **VALIDATED-with-changes** |
| N29 | **PASS-with-changes** (headline qualified) | M24 **VALIDATED-with-changes** |
| N23 | **PASS-with-changes** | — |
| N26 | **PASS** | — |
| N28 | **PASS-with-changes** | — |
| N21 | **PASS-with-changes** | M20 **VALIDATED-with-changes** |
| N24 | **PASS-with-changes** | — |
| R0 | **PASS-with-changes** | — |

## N27 — PASS-with-changes
- **Selection frozen before values:** predeclaration 21:43:28Z, then the selection freeze 21:43:43.79Z, then the first payoff table 11 s later.
- **Selector reproduced from scratch:** eligibility was rebuilt from the N2 key bytes, and `default_rng([base,0x4e57,cond,actor]).choice(...,16)` reproduces all 256 IDs. The keys are disjoint from N11/N6 (319 exclusions per condition) and from N22/N24/N25. Only the key IDs are fresh; own hands can repeat.
- **Structural worlds:** independently enumerated, matching the saved worlds in all 256 contexts. Posteriors are identical to N2's frozen supports, and all 463,102 Q entries are 0 or 10+bid.
- **103 decision-relevant / 153 indifferent** reproduced exactly.
- **Certificates:** every q is exactly feasible, sum q*E = theta*b exactly, and my own big-integer exp/ln enclosures reproduce **100 safe / 3 inferior / 0 uncertified**. The smallest slack is 0.0466 (key 2296).
- **Numerical wrong choices: 3**, the same three keys.
- **Exact ideal regrets:** 2296 -> **70/67**, 2699 -> **10/29**, 233 (confirmation) -> **20/59**. All three are NT with the hero leading on bid 0. The ideal decision is fully determined in each, so these regrets are exact, not just lower bounds. The finding replicates across stages (2 screen, 1 confirmation); trump has 0.
- **Flags reproduce:** 40 solver failures, 117 residual flags, 44 ambiguous. None affects validity.
- **Changes:**
  - state that the regrets are exact;
  - in 2296 and 2699 actions 0 and 1 have identical payoff columns;
  - "all 3 cards" means the hero's first-trick turn;
  - keep the shared private-TA payoff limitation.
- **M23 VALIDATED:** the Pinsker/entropy-gap argument holds with p* possibly having zeros, and needs no finite-theta attainment.

## N20 — PASS
- **All 448 endpoint LPs rebuilt** from round12/N9 + N12 arrays. Primal feasibility, dual feasibility over **every** structural world, and **zero gap** all hold in exact rationals: 0/448 failures.
- **Negative controls:** the checker correctly rejects a non-optimal primal (gap 120/11) and a perturbed dual.
- **No N19 value moved:** all 448 values equal N19's. Classification **215 strict / 9 tie / 0 wrong** (whole advantage value pinned at 212). Tie costs 48/77, 910/317, 12/47, 66/205.
- **Provenance:** `git diff 58a99bc9c HEAD -- N19` is empty, and all 236 N20 input hashes match.
- **Wording point:** "215 strictly identified" refers to the winning action; the full value is pinned at 212.

## N25 — PASS-with-changes
- **All 64 contexts reproduce:** 19 relevant / 45 indifferent, and every saved q is exactly feasible.
- **Own 400-bit fixed-point exp/ln** (not Decimal) reproduces every entropy gap; the largest is 1.736e-8. All 25 lower bounds are positive, **19/19 are certified**, and the smallest slack is 0.1441.
- **The 13 P-fallbacks are all contexts where p* = P exactly**, so they are correctly certified. The mixture step could not repair negative entries off P's support; that is a design weakness, not an error.
- **What the 19 actually certify:**
  - 5 have p* = P, so the result is trivial;
  - 2 have constant contrasts;
  - 8 are weak dominance;
  - **6 have mixed-sign contrasts with p* != P**, and those are where the certificate does real work.
- **N24 inputs unchanged:** 65 hashes match after CRLF normalization, and git is clean.
- **M22 VALIDATED-with-changes.** Every step checks. Two assumptions must be written into the proof:
  1. action values are linear in the belief over a **fixed** payoff table (a belief-adaptive continuation would break the argument);
  2. the Pythagorean/I-projection link KL(P||Q_theta) = KL(P||p*) + KL(p*||Q_theta).

## N29 — PASS-with-changes; headline must be qualified
- **The inputs are N27's three ideal-inferior witnesses** (largeNT keys 2296, 2699, 233), not N22's. The values inherit N27's tables, which are now audited.
- **Joint-mixture repair:**
  - It preserves all 27 card-holder marginals **exactly** at all 7 lambda in all three contexts, and every mixture is a valid distribution.
  - **But only 2296 succeeds at a genuine mixture (lambda = 1/20).** In 2699 and 233 the first success in the fixed grid is **lambda = 1, i.e. the true posterior itself**, an identity control.
  - Auditor post-hoc exact thresholds show genuine mixtures do work below 1 in all three: about 0.0427, 0.7888 and 0.7060. The fixed grid simply stepped from 1/2 to 1.
- **Unary-product repair, 2/3 confirmed:**
  - 2296 succeeds at beta=1/4 (marginal error 0.067) and 2699 at beta=2 (0.577). Neither preserves marginals.
  - For 233 the predeclared direction is undefined, because no posterior world strictly favours the optimum. That makes it a scope failure, not family impossibility.
  - A post-hoc float check finds a same-family repair for 233 by tilting toward an off-posterior world. **The 2/3 is a property of the predeclared route, not of the product family.**
- **Changes:**
  - headline wording: "joint repair: 1/3 at a non-identity grid point, 2/3 only at lambda=1 (identity)";
  - the KL column is an *increase* over beta=0 (absolute KL 1.8748 and 7.2867);
  - fix the RESULTS table separator;
  - the protocol's "24 product records": only 16 ran;
  - decisions are correct for the whole tied top set;
  - provenance is N27.
- **M24 VALIDATED-with-changes:** the same three wording points.

## N23 / N26 / N28 — timing semantics
Every ratio, CI and gate was reproduced from raw records by an independent reader with its own t quantiles. **No grid, window or n was changed after data**: all 72, 70 and 77 frozen files are unchanged, and each protocol precedes its first raw file. Calibration and validation seed bases are disjoint. **Zero policy games** ran in any of the three. N26 is a scope failure (`n_policy_games: 0`, `scientific_effect: null`). N23 is a sampler diagnostic, not a score null.

- **N23 — PASS-with-changes:**
  - The clock is wall time (`perf_counter`), with no pilot.
  - The calibration gate was point-only. Its M=128 CI [0.755, 1.268] would have failed the validation CI rule.
  - The grid is non-monotone (M=64 0.66, M=48 0.85), and the ratio depends heavily on the statistic chosen (validation: per-game mean 0.657, pooled 0.531). Read the M=128 selection as noise-dominated.
- **N26 — PASS:**
  - The clock is wall time. Calibration fails under every ratio statistic.
  - Host contention left the samples small (median C 48 proposals).
  - The pilot is about half of every decision's cost and is equal for both arms by construction.
- **N28 — PASS-with-changes:**
  - **Process CPU governs, and the CPU result is robust across statistics:** pooled 1.037 / 1.026, geometric mean 1.025 / 1.022.
  - **Disclosures needed:**
    - `process_time` on this host steps in **1/64 s**, so the 0.100 s pilot is about 7 ticks;
    - median wall / CPU is about 7–12;
    - the pilot is about half of each decision's cost and equal by construction;
    - the **main-phase-only** CPU C/B is 1.070 [0.815, 1.326] and 1.082 [0.906, 1.259], which would fail the CI rule;
    - under N26's wall rule both N28 stages fail.
  - **"CPU-matched, not wall-matched" is the only correct description.**
  - Add a new STATUS line saying the legacy "games gate=True" field means the CPU gates passed and authorises no games.

## N21 — PASS-with-changes
- **All 224 radii** were recomputed with an independent exact simplex and full certificates: **77 infinite / 9 zero / 138 positive finite**, and **15 allow strict reversal**. The 9 zero radii are exactly N19's 9 ties.
- **Screen replay:** 13,440 decisions from saved logits, 0 mismatches. There are 10,006 screen-positive decisions, none wrong; **76 wrong decisions, all screen-negative.** The 24 CIs reproduce and are correctly labelled optimizer-only.
- **Changes:**
  - **Key S2R4n2_t-1/161 has radius 0 *and* allows strict reversal**, so in that condition arbitrarily small marginal error can strictly prefer the wrong action. "5/22" is the minimum over **positive** radii only.
  - Report 76/13,440 beside the zero-regret screen claim.
  - Zero-width CIs come from identical paired differences.
- **M20 VALIDATED-with-changes:** state the two-action setting; add the key-161 caveat; note that a finite radius is at most 1.

## N24 — PASS-with-changes
- **All 128 fits re-forwarded** from the saved theta without an optimizer, and every field matches. **Zero true regret** on all 19 relevant contexts in both procedures.
- **Flags are per procedure:** 16 solver failures / 24 residual flags / 6 ambiguous margins (fit-level totals 32/48/12). The cap is non-binding (max 62 of 2,000 iterations), and the tight fit's theta is bit-identical.
- **Flagged fits are included, not dropped:** 11 of 19 relevant contexts carry a flag. Every ambiguous near-tie involves only truly optimal actions.
- **Changes:** say "per procedure", and report the 11/19 flagged count.

## R0 — PASS-with-changes
- **Recounts:** 34,656 contexts, 20 fits and 480 candidates.
  - Hands are disjoint across all stages.
  - An independent forward pass gives 0 mismatches.
  - The gate outcomes and N14's zero games are reproduced.
  - Held CIs match to 8 decimals, and all 542 data hashes match.
- **One literal inaccuracy:** R0 wrote `round12/N14/__pycache__/verify.cpython-312.pyc` (gitignored bytecode), so "all round12 files stayed read-only" needs that qualification. N14's results folder is untracked, so the read-only claim rests on file times and hashes, not git. No seeds were used.

## Inherited limitation (all tasks)
As in N22, no auditor re-derived the integer payoff tables from the engine's own rollouts. They are checked through structural invariants (hit-or-zero values, legal sets, complete structural worlds, posterior identity against frozen N2/N9/N12 data), which held without exception.

## Effect on the paper's claims
- The boundary result is fully supported on audited evidence: N19, N20, N22, N27 and N25.
- One-step marginal identification holds (0/224 wrong; N20 certifies globally). It fails with private continuation: N22's four exact witnesses, and N27's 3 of 103 decision-relevant fresh keys, with exact ideal regrets 70/67, 10/29 and 20/59, replicated across stages in NT.
- **Repairability must be stated as qualified:** an exact marginal-preserving joint mixture repairs all three, but at a non-identity fixed-grid point in only one (others at post-hoc thresholds of about 0.79 and 0.71). Unary-product repair works along the predeclared direction in 2/3.
- **One-step identification has a sharp edge** (N21 key 161: radius 0 with strict reversal available).
