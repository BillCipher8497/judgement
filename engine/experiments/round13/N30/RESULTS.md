# N30 — CPU-budgeted belief-in-search policy games: results

Claude, 2026-11-27. **Self-checked; pending external review.** The predeclared protocol is PROTOCOL.md (with its pre-data amendment). Sources were frozen (65 hashes) and committed in `62a7d428f` before any draw. The collision check passed, and one worker ran under an 8-hour hard stop.

Run: a resource gate of 2 blocks (timing only; outcomes excluded) **passed**, with a forecast of 10,701 s against 28,768 s remaining. Then 300 screen blocks (bases 2560000000+g) and 300 confirmation blocks (2570000000+g) completed, each a three-arm paired game with hero g%4. **Zero pilot-cap hits** in all 5,400 games.

The independent reader (`verify.py`, written separately from the run summary) checked every game: identity, seat and seed; totals equal the sum of round scores; 10+bid or 0 scoring; tricks; and the dealer hook. **0 problems.** It also reproduces every summary contrast to 1e-9.

## Primary: C − B hero score (points per 25-round game)
Four-seat stratified Welch t95, n=300 paired games per stage.

| stage | C − B | 95% CI |
|---|---|---|
| screen | −0.297 | [−0.851, +0.258] |
| confirmation | −0.560 | [−1.119, −0.0006] |

**Predeclared rule → no replicated difference.**
- The screen CI includes 0.
- The confirmation CI lies just below 0, so C is nominally worse there.
- This is not an equivalence claim.

At equal per-decision CPU, the learned capacity-product proposal with L/q weights does not detectably beat the uniform-proposal bid-informed sampler aimed at the same target. If anything it trends slightly worse. Its effective sample size is much lower:

| arm | mean ESS (screen / confirmation) | proposals per decision | distinct output worlds of 16 |
|---|---|---|---|
| C | 134 / 144 | about 650 | 12.6 |
| B | 546 / 518 | about 1,600 | 14.0 |

The learned proposal is sharper than the bid-only target, so importance weights concentrate; this matches N4 and N23.

## Secondary (same rule, labelled secondary, no multiplicity correction across the three contrasts)

| contrast | screen | confirmation | rule |
|---|---|---|---|
| P − B | +0.507 [+0.005, +1.008] | −0.027 [−0.535, +0.481] | no replicated difference |
| P − C | +0.803 [+0.287, +1.319] | +0.533 [+0.0002, +1.066] | **both above 0: replicated (secondary)** |

- **P − C is the one replicated secondary difference.** Searching with the learned belief itself as the target (P) beats using it as an importance proposal for the bid-informed target (C) at equal CPU.
- **It must be read with caution:**
  - the confirmation lower bound is +0.0002;
  - three secondary contrasts were tested without correction;
  - the effect is about 0.3–0.5% of a hero score near 168.
- **The learned target does not beat the bid-informed target (P − B)** on replication.

Ties-as-win differences are all null in both stages (|mean| ≤ 0.013, every CI includes 0). Table total, mean-opponent score and active-decision contrasts are all null in both stages.

## Compute matching (governing clock: process CPU)
Per-game hero-sampler CPU ratio, mean of per-game ratios, paired t95, n=300 games.

| | screen | confirmation |
|---|---|---|
| C/B CPU | 1.0211 [1.0096, 1.0326] | 1.0205 [1.0089, 1.0321] |
| P/B CPU | 1.0227 [1.0110, 1.0344] | 1.0158 [1.0039, 1.0277] |
| C/B geometric (log-ratio mean) | +0.0161 | +0.0154 |
| C/B pooled | 1.0154 | 1.0170 |
| C/B main-phase only | 1.050 [1.029, 1.071] | 1.044 [1.024, 1.064] |
| C/B wall (secondary) | 1.030 [1.007, 1.054] | 1.027 [1.007, 1.048] |

**The predeclared game-level CPU-matching label holds in both stages:** the mean is in [0.90, 1.10] and the whole CI is in [0.80, 1.20]. So the C − B contrast is "CPU-matched at game level". The arms differ by about 2% in CPU, systematically favouring C and P slightly, because each arm's main phase repeats its own pilot batch count. Wall time is also within about 3–4%, but it was not a gate.

## Arm means (descriptive)

| arm | hero mean (screen / confirmation) | sampler CPU per game (s) | game wall (s) |
|---|---|---|---|
| B | 167.99 / 168.24 | 1.59 | 2.2–2.3 |
| C | 167.69 / 167.68 | 1.62 | 2.2–2.3 |
| P | 168.50 / 168.21 | 1.61–1.62 | 2.2–2.3 |

## What this does and does not show
- **The equal-K handicap is gone, and still no learned arm beats the bid-informed reference on replication.** This is the first time the N4 question has been run at matched compute. It does not re-label N4's equal-K null, which is still pending external review.
- **Scope:**
  - one shared-load Windows host;
  - one hero against 3×TA;
  - search only on non-forced decisions with ≤3 cards in NT rounds of original n ≥ 3, about 8–10 per game; every other decision is TA+v2 and identical across arms;
  - K=16 PIMC MaxN;
  - CPU matching only, so no latency claim;
  - no human, other-pool or 52-card generalization beyond this table.
- **Small effects are expected:** the intervention touches only a few decisions per game, so effects of a fraction of a point are what this design can detect. The CIs bound any C − B gain at under about 0.26 points/game in both stages.

## Files
- `results/games/<stage>/<g>/{B,C,P}.json` and per-decision `d*.json/.npz`;
- `results/{screen,confirmation}_summary.json`, `results/verification.json`, `results/resource_gate.json`, `results/preflight.json`, `results/sources.json`;
- STATUS.txt.

## Storage
The per-decision proposal arrays (`d*.npz`, 276 MB) are kept locally and are not committed, following the convention for bulk caches. Per-decision metadata (`d*.json`: choice, scores, CPU/wall, ESS, `raw_sha256` of each npz) and every game record are committed. The npz files can be checked against their recorded hashes.


---

## Claude external audit (2026-11-28) — PASS-with-changes

Verdict and full evidence: `CLAUDE_AUDIT_2026-11-28.md` at the repo root;
auditor scripts in `round13/AUDIT_2026-11-28/`. The auditor wrote its own reader
over the saved arrays, imported no N30 code and did not rerun `verify.py`.

**What was recomputed and matched:** every per-game record and **all 13,690
per-decision records at full depth** in both stages — importance weights against
each arm's own rule, ESS and max weight, systematic resampling indices from
`weights` and `resampling_u`, unique proposals and unique output worlds,
`effective_M`, the pilot's 0.100 s CPU stop, the per-decision to per-game CPU and
wall sums, the predeclared search conditions (NT only, at most 3 cards, seat
g%4, at least 2 legal actions), the argmax-with-lowest-card choice, the seed
addresses, 10+bid/0 scoring for all 4 seats in all 25 rounds, totals against
round-score sums, hero = g%4, the shared deal seed per block, and every
contrast, ratio, gate verdict, cap count and arm mean to 1e-7. **0 problems.**

**Firstness confirmed.** `git diff 62a7d428f HEAD` is empty on PROTOCOL.md,
lib30.py, run.py, preflight.py, self_check.py, sources.json and preflight.json.
The pre-data amendment is present in PROTOCOL.md **at 62a7d428f itself**, so it
is genuinely pre-data. Timeline: collision check 17:11:49Z, sources committed
17:13:42Z, first resource outcome 17:14:21Z, first scientific game 17:14:25Z.
The primary rule was therefore not reinterpreted after the confirmation interval
came back nearly excluding zero, and CPU was predeclared as the governing clock.

### Required changes, applied here

1. **Game count corrected.** The body of this file says "zero pilot-cap hits in
   all 5,400 games". Recounting the saved records gives **1,806 games**: 6
   resource (timing only, outcomes excluded) and **1,800 scientific** = 300
   blocks x 3 arms x 2 stages. 5,400 triple-counts the arms. Cap hits are **0**
   in all 1,806.
2. **The primary's confirmation sign is decided at the boundary.** Its upper
   bound is -0.0005956, the same knife edge as P-C's +0.0002 lower bound. "C is
   nominally worse on the confirmation" should be read as boundary-decided, and
   neither sign should be leaned on.
3. **What `sampler_cpu` measures.** It is the outer total from the start of
   setup to after weighting and systematic resampling, not pilot + main: it
   exceeds that sum on 1.8% of decisions by at most one 1/64 s tick (mean
   surplus 0.00028 s over 13,690 decisions). The game-level gate was applied to
   this total, in which the pilot — equal across arms by construction — is about
   half the cost; that is why the main-phase-only ratio (1.050, 1.044) is larger
   than the matched total ratio (1.021).

No scientific conclusion changes. "No replicated difference" on the primary is
the correct reading of the frozen rule, the CPU-matched-at-game-level label is
earned in both stages, and the replicated secondary P-C remains correctly
labelled weak and uncorrected.
