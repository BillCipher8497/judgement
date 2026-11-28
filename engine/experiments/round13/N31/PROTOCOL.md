# N31 — Matched learner objective/family controls on the multi-step boundary (predeclared)

Claude, 2026-11-27, written before any N31 data, fit or seed draw. Supersedes N31/PROPOSAL.md. All results are held local pending external review.

## Question
N27 showed that the *ideal* product belief chooses a truly inferior action at 3 of 103 decision-relevant fresh multi-step keys. N29 showed a joint (marginal-preserving) mixture can repair such cases. **Do learned beliefs behave the same way?** Specifically, with everything else matched, does training objective (per-card marginal cross-entropy vs joint posterior log-likelihood) or family (product vs mixture of products) change exact multi-step decision regret on held-out own hands?

## Setting (fixed)
- **Condition:** S3R4n3_t-1 (no-trump, 12-card toy), the only condition in which N27 found ideal-product failures. Trump is out of scope.
- **Decision point:** the N27 eligibility rule. The hero holds all 3 cards at its first-trick turn, reach_count ≥ 2, and has at least 2 legal cards.
- **Payoffs:** Q(w,a) is computed by the frozen N22 rollout under the fixed private-TA continuation, over the key's structural worlds.
- **Posterior:** uniform on reaching worlds, from the frozen round12/N2 supports.
- **Data:** read through the frozen N22 `study22.corpus` / `structure` / `rollout` functions, read-only.
- **Exclusions:** every key ID used by N6, N11, N22, N24, N25, N27 or N29 is excluded from **all** N31 sets. Known witnesses are never used for training, selection or evaluation.

## Splits (by own hand; frozen before any fit)
- Every eligible key's own original hand is hashed with SHA-256 over `[2580000000, 0x4E5F, hand]`. Thresholds on the hash assign the hand to train (70%), validation (10%), screen (10%) or confirmation (10%). Every key of a hand stays in one split.
- **Counts:** train up to 8,000 keys and validation up to 1,000. Screen and confirmation each take up to 1,024 keys, chosen by the lowest hash priority within their split.
- Payoff tables are built only for screen and confirmation keys.

## Learners (matched)
- **Shared encoder:** a 2-layer MLP (128, 128, ReLU) over observable features only:
  - own hand: 12 one-hot;
  - all four bids, relative to the hero: 4×4 one-hot;
  - first-trick cards already played, by relative seat: 3×12 one-hot;
  - hero relative position to the dealer: 4 one-hot.
- **Output:** per (card, opponent-holder) logits for all 12 cards × 3 holders. Only the key's unseen cards are used.
- **Belief law:** q(w) ∝ exp(Σ_u θ[card_u, owner_w(u)]) over the key's **structural world list** F_k. Normalization over F_k is exact (at most 1,680 worlds).
- **Arms:**
  - **A, product + marginal CE:** cross-entropy of each unseen card's holder against the exact posterior card-holder marginals (softmax over holders allowed by voids). Decisions use the same capacity-conditioned product over F_k.
  - **B, product + joint NLL:** −E_P log q(w), the posterior-KL objective. Same family as A.
  - **C, mixture of 4 products + joint NLL:** q = Σ_k π_k q_k, with mixture logits from the same encoder.
- **Training:** identical for all arms:
  - CPU PyTorch 2.15.0, float64, Adam 1e-3, batch 64 keys, 40 epochs;
  - epoch chosen from {10, 20, 40} by validation loss in the arm's own objective;
  - **5 optimizer seeds per arm** from SeedSequence([2590000000, 0x4E5F, arm, seed]);
  - torch threads = 1.
- **Decision:** argmax_a Σ_w q(w) Q(w,a), with the lowest action index winning ties within 1e-12.

## Primary contrast and rule (predeclared)
- **Unit:** decision-relevant held keys, where true action values are not all equal. Per key, regret is the exact true regret of the chosen action, averaged over the 5 seeds of an arm.
- **Primary:** mean regret **C − A** on screen decision-relevant keys. The CI is a cluster-robust t95 over own-hand clusters, since keys share hands.
- **Decision rule:**
  - "C reduces regret" only if both the screen and the confirmation CIs lie below 0;
  - "C increases regret" only if both lie above 0;
  - otherwise **no replicated difference**.
- **Secondary**, same rule but labelled secondary:
  - B − A (objective at a fixed family) and C − B (family at a fixed objective);
  - wrong-choice rate per arm;
  - exact joint KL(P‖q) and maximum marginal error per arm;
  - two exact per-key references on the same keys: the ideal product p* (numerical posterior-KL fit as in N27, flagged by solver status) and a uniform-belief control on F_k, which shows whether the measure has power.
- **Seed intervals:** optimizer-seed t95 (n=5) are reported separately and labelled optimizer-only. Key/hand cluster intervals cover hand sampling within this toy corpus only.

## Gates
- **Collision check:** run before use of bases 2580000000/2590000000, against recorded seed roots/states and integer tokens.
- **Resource gate:** time 16 pilot payoff tables. The forecast for all held tables plus training must fit the hard stop, otherwise report a scope failure and do not reduce n.
- **Capacity check (before fits):** on 64 train keys, an unconstrained per-key product fit (N27 style) and the arm-C mixture fitted per key reach their family optima. This is reported only and cannot stop the run.
- **No changes after outcomes:** no change to features, epochs, arms or counts after any held outcome.

## Limits
- These are toy-corpus results only: one condition, a fixed private-TA continuation, and an amortized learner over observable features.
- Not prevalence, not 52-card, not game score.
- Payoff tables are checked by invariants, not re-derived independently.
