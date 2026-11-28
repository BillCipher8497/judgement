# N32 — Is the boundary learners' gap a training-budget artifact? (predeclared)

Claude, 2026-11-28. **Written before any N32 data, fit or seed draw.** No compute
has been started and no seeds have been drawn. All results will be held local
until externally reviewed.

## Question
N31 found that matched learners on the multi-step boundary keys carry 5–10× the
decision regret of the ideal product belief, and that **every one of its 15 fits
selected epoch 40, the top of its {10, 20, 40} grid, with validation loss still
falling**. N31's own protocol forbade extending that grid after seeing the data,
and the external audit of 2026-11-28 recorded the boundary selection as a
limitation on the whole comparison.

So N31 cannot distinguish two readings:

- **budget artifact** — the learners were simply under-trained, and a longer
  budget closes most of the gap to their family's own per-key optimum;
- **structural** — amortising over observable features costs a gap that more
  epochs do not remove.

**N32 asks exactly that, with a new protocol and fresh seeds.** It is not an
extension of N31: N31's grid was frozen before its data and stays frozen, its
models are never refitted, and none of its numbers are relabelled.

## Setting (fixed, and deliberately the same as N31 so the question is about budget)
- **Condition:** S3R4n3_t-1, the 12-card no-trump toy.
- **Decision point:** the N27 eligibility rule — the hero holds all 3 cards at
  its first-trick turn, reach count ≥ 2, at least 2 legal actions.
- **Payoffs:** Q(w,a) from the frozen N22 rollout under the fixed private-TA
  continuation, read-only. These tables were independently re-derived on
  2026-11-28 with zero mismatches.
- **Posterior:** uniform on reaching worlds, from the frozen round12/N2 supports.
- **Belief law:** q(w) ∝ exp(Σ_u θ[card_u, owner_w(u)]) over the key's structural
  world list F_k, normalised exactly over F_k.
- **Arms, unchanged from N31 and matched to each other:** A (single product,
  per-card marginal cross-entropy), B (single product, joint posterior NLL),
  C (4-component mixture of products, joint NLL). Shared encoder — a 2-layer
  MLP (128, 128, ReLU) over the same 80 observable features — shared optimizer
  and shared data.

## What is new
1. **The epoch grid.** {40, 160, 640}, selected by validation loss in the arm's
   own objective. Epoch 40 is retained **as the shortest budget**, so N32
   contains N31's budget as its own control arm rather than comparing across
   tasks.
2. **Fresh splits and fresh held keys.** Own-hand hashing from a **new** base, so
   the held hands are not N31's. Every key id used by N6, N11, N22, N24, N25,
   N27, N29 **or N31** is excluded from all N32 sets, and the known witnesses
   (1477, 1965, 233, 2296, 2699) are never used.
3. **A measured family floor.** For every held key the per-key family optimum is
   fitted directly — the single product by L-BFGS on the convex 27-parameter
   objective (which is the family optimum), and the 4-mixture by a predeclared
   Adam schedule, 4,000 steps × 3 restarts (an upper bound on its optimum). The
   amortisation gap is then measured against the learner's **own** family, not
   against the other family's floor. This is the correction the 2026-11-28 audit
   required of N31's reporting, built into the design here.

## Splits (frozen before any fit)
- Each eligible key's own original hand is hashed with SHA-256 over
  `[2600000000, 0x4E60, hand]`; thresholds assign the hand to train (70%),
  validation (10%), screen (10%) or confirmation (10%). Every key of a hand
  stays in one split.
- **Counts:** train up to 8,000 keys, validation up to 1,000, screen and
  confirmation up to 1,024 each, chosen by lowest hash priority within the
  split. Payoff tables are built only for held keys.

## Training (identical across arms and budgets)
- CPU PyTorch 2.15.0, float64, Adam 1e-3, batch 64 keys, 1 thread.
- **5 optimizer seeds per arm**, from `SeedSequence([2610000000, 0x4E60, ord(arm), seed])`.
- A single run per (arm, seed) trains to 640 epochs, with the state saved at 40,
  160 and 640. No run is restarted, and no learning-rate schedule is added.
- **Decision:** argmax_a Σ_w q(w) Q(w,a), lowest action index winning ties within 1e-12.

## Primary contrast and decision rule (predeclared)
- **Unit:** decision-relevant held keys (true action values not all equal).
- **Primary quantity:** per arm, the **amortisation gap** in nats,
  `G = mean held joint KL(P‖q_learner) − mean held joint KL(P‖per-key optimum of the same family)`,
  averaged over the 5 seeds.
- **Primary contrast:** `G(640) − G(40)` for arm **C**, with an own-hand
  cluster-robust t95 interval over held keys.
- **Rule:**
  - **"budget closes the gap"** only if **both** of these hold in **both** the
    screen and the confirmation stage: the `G(640) − G(40)` interval lies
    entirely below 0, **and** the point estimate of `G(640)` is at most
    **0.10 nats**, a threshold fixed here before any data;
  - **"the gap is structural at this budget"** only if, in both stages, the
    `G(640) − G(40)` interval includes 0 **or** `G(640)` exceeds 0.25 nats;
  - otherwise **partial closure**, reported as such with both numbers. This is
    never an equivalence claim.
- **Secondary**, same rule, labelled secondary:
  - the same contrast for arms A and B;
  - mean exact decision regret per arm at each budget, and the C−A regret
    contrast at 640;
  - wrong-choice rate per arm per budget;
  - the ideal product belief p\* and a uniform-on-F control on the same keys,
    as in N31, so the measure's power is shown again on the new held set;
  - validation loss at 40, 160 and 640, to say whether 640 is itself a boundary.
- **Interval types stay distinct:** own-hand cluster intervals cover hand
  sampling within this toy corpus only; optimizer-seed t95 (n=5) are labelled
  optimization-only; the per-key family optima are exact or flagged-numerical
  and carry no sampling interval.

## Gates
1. **Collision check**, before any use of bases 2600000000 and 2610000000:
   against every recorded seed root and state in `engine/experiments`, and
   against whole-integer tokens across the tracked tree and untracked text
   files. If it fails, nothing runs. (`results/preflight.json`.)
2. **Resource gate.** Time one (arm C, seed 0) fit to 40 epochs and one per-key
   mixture fit. The forecast for 15 runs at 640 epochs, plus all held payoff
   tables and all per-key family fits, plus 1,800 s of slack, must fit inside
   the recorded absolute hard stop. If it does not, **record a scope failure and
   do not reduce the budget, the grid, the seeds or n** — a reduced-budget run
   would answer N31's question again instead of this one.
3. **Boundary check (reporting, not stopping).** If every fit again selects the
   top of the grid, say so prominently: the answer is then "640 is still a
   boundary", and no convergence claim follows.

## No changes after outcomes
No change to features, arms, grid, counts, seeds, thresholds or the primary rule
after any held outcome is seen. The 0.10 and 0.25 nat thresholds above are fixed
by this document.

## Absolute hard stop
**To be recorded in `STATUS.txt` immediately before launch, as a fresh absolute
UTC timestamp.** Expired deadlines from earlier tasks never carry over, and no
N32 compute may start without one.

## Limits, stated in advance
- One toy no-trump condition, a fixed private-TA continuation, and amortized
  learners over observable features. Not prevalence, not 52-card, not game score.
- A negative answer bounds *this* architecture and schedule at *these* budgets.
  It is not a statement about amortised belief models in general.
- A positive answer would say that N31's gap was largely budget, which would
  **weaken** the practical claim the paper currently makes from N31. That
  direction is accepted in advance.
