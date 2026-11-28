# N30 — CPU-budgeted belief-in-search policy games (predeclared)

Claude, 2026-11-27. Written before any N30 draw. Supersedes N30/PROPOSAL.md (Codex). All new results are held local until externally reviewed.

## Question
N4 compared search beliefs at equal K. N18 then showed this gave the learned arm about half the reference arm's sampler time. N23, N26 and N28 each tried to match compute honestly and stopped at their own gates; N28 finally passed both process-CPU gates (C/B 1.0325, 1.0331). **N30 runs the policy games that apparatus was built for:** does a learned proposal (C), or a learned search target (P), improve play over the bid-informed reference (B) when every arm gets the same per-decision CPU budget?

## Governing clock — decided up front
**Process CPU time (`time.process_time`) governs.** It is the only clock with two passed predeclared gates (N28 calibration and validation). Wall time is recorded for every decision and game and reported as a secondary diagnostic, but nothing is matched on wall time. N28's wall interval is much wider, and the board records CPU matching as distinct from wall matching. N30 claims CPU matching only.

## Fixed design
- **Table:** the 25-round ladder; one hero in seat g%4 against three TA opponents. ModelBidder bids for every seat.
- **When the hero searches:** only on non-forced hero decisions with ≤3 cards in hand, in **NT rounds of original n ≥ 3**. These are N28's validated snapshot conditions.
- **Search:** PIMC MaxN (neutral) over K=16 resampled worlds, lowest-card tie-break.
- **Everything else:** the hero plays TA+v2, so arms are identical outside the searched decisions.
- **Controller (N28 semantics, unchanged):**
  - a discarded pilot draws batches of 16 until process CPU reaches 0.100 s, counting its own setup (minimum 1 batch, maximum 2048);
  - then a fresh, independent main stream draws exactly the pilot's batch count;
  - weights, normalization and systematic resampling to 16 are included in sampler cost;
  - the frozen models are loaded once, outside the timings.
- **Arms:**
  - **B:** uniform structural proposals, weight L. Target π_BI.
  - **C:** frozen N1 capacity-product q, weight L/q. Same target π_BI.
  - **P:** q, weight 1. The target is the learned belief.
  - L is the canonical BidLikelihood (eps 0.02, tau 0, hook-legal). All arms compute L for every proposal.
- **Code:** a new module, `N30/lib30.py`, that imports N23/N4/N1 code read-only. No frozen file is edited.

## Seeds and counts (fixed)
- **Bases:** resource 2550000000, screen 2560000000, confirmation 2570000000; domain 0x4E5E.
- **Addresses:** the game deal seed is base+g. Decision addresses are [base, DOMAIN, g, 99, idx, stream], with streams 0 pilot / 1 main / 2 resampling.
- **Collision check:** run before any draw against every recorded seed root/state and whole-integer base token in the repository (`results/preflight.json`). If it fails, nothing runs.
- **Pairing:** common deal seeds pair the arms; arm execution order rotates by g%3.
- **Resource:** 2 blocks. Outcomes are excluded from all inference; timing only.
- **Screen:** 300 complete three-arm blocks. **Confirmation:** 300 complete three-arm blocks.
- **No changes after outcomes:** no extension, reselection, seed swap or count change after any outcome is seen.

## Gates
1. **Resource gate:** forecast = 600 × (max resource block wall seconds) + 1800 must fit before the recorded absolute hard stop. If it does not, record a scope failure, run no science and do not reduce n.
2. **Game-level CPU check (labelling, not stopping):** compute the paired per-game ratio of total hero-sampler CPU, C/B, on the screen stage (mean of per-game ratios, t95 over games).
   - The C−B contrast may be called **"CPU-matched at game level"** only if the mean is in [0.90, 1.10] **and** the whole 95% CI is in [0.80, 1.20].
   - Otherwise it is reported as "decision-level CPU-controlled; game-level ratio X [CI]".
   - Scores are reported either way.
   - P/B is reported descriptively; it has no prior calibration gate.

## Primary contrast and decision rule
- **Primary:** C − B hero score (points per game). Reported separately on screen and confirmation, each n=300 paired games, with a four-seat stratified Welch–Satterthwaite t95 CI (N26's frozen formula).
  - "C improves on B at equal CPU" is claimed only if **both** stage CIs lie entirely above 0.
  - "C is worse" is claimed only if both lie entirely below 0.
  - Otherwise: **no replicated difference.** This is not an equivalence claim.
- **Secondary (same rule, labelled secondary):**
  - P − B and P − C score contrasts;
  - ties-as-win difference (from totals), table total and mean opponent score for each contrast;
  - per-game sampler CPU and wall ratios, active decisions, ESS, unique output worlds and pilot-cap hits, with games as clusters.

## Interpretation limits
- This is a single shared-load host, one hero, against 3×TA. NT-only search with ≤3 cards.
- CPU, not wall: no latency claim. No human or other-pool claim.
- C and B share a target, so a C−B difference measures proposal efficiency under a fixed CPU budget. P−B changes the target.
- N4's equal-K null is not re-labelled by this task.

## Pre-data amendment (2026-11-27, before any N30 draw): applying the N28 timing audit
- **Clock resolution:** `process_time` on this host steps in 1/64 s, so the 0.100 s pilot is about 7 ticks.
  - Matching is therefore asserted only at the **game level**: the per-game sum over all searched decisions, about 10 per game.
  - Per-decision CPU is recorded raw. Its tick distribution is reported, but it is never used as a matching unit.
- **Sensitivity reports** (descriptive, same t95 over games):
  - geometric (log-ratio) per-game C/B CPU ratio;
  - pooled ratio sum C / sum B;
  - main-phase-only per-game CPU ratio (the pilot is equal by construction);
  - wall-clock per-game ratio.
  - None of these changes the gate or the primary.
- **Resource gate** is sized on wall time, which already includes host contention: 600 × max resource block wall + 1800 s.
- **Collision check:** passed at 2026-11-27T17:11:49Z with 0 collisions against 498,870 recorded addresses and 2,993,325 states, and no integer-token hits (`results/preflight.json`).
