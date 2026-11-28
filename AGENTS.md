# AGENTS.md — Judgement research, published scope

This is the curated public handoff, not the full private research history.
Read `CLAUDE_AUDIT_2026-11-16.md`, `PUBLICATION_MANIFEST.json` and
`engine/paper/EVIDENCE.md` before extending claims. Both public AGENTS copies
must remain byte-identical.

## Project and rules

Owner: Arvin. Head of research: Codex. Judgement is a four-player trick-taking
game with general-sum exact-hit score incentives. The confirmed rules use a
52-card deck, a 25-round ladder 13,12,...,1,...,13 and rotating
spades/hearts/diamonds/clubs/no-trump. Dealer moves left; the player to the
dealer's left bids and leads first. Dealer bids last and cannot make total
bids equal the number of tricks. Follow suit when possible; a void player may
play any card, without an obligation to trump. Exact hit scores 10+bid; miss
scores zero. Trick winner leads next. Every tied game leader counts as a win;
recompute this from totals because the engine's legacy wins field splits ties.

## Working conventions

- Add new modules; do not modify existing core files or policies.
- Pair comparisons on common seeded deals and rotate full-game hero g%4.
  Preserve fixed-hero exceptions specified by exact finite-game protocols.
- Every empirical estimate keeps n and a 95% CI. Full enumerations and
  optimization bounds are exact objects, not sampling intervals.
- Predeclare contrasts, seeds and a fresh hard stop before long jobs; save
  complete checkpoints incrementally and keep STATUS files append-only.
- One Judgement compute worker is authorized alongside unrelated jobs.
  Do not stop those jobs or repeat the resource-permission question.
- Keep tests green: from engine, `python -m pytest -q -p no:cacheprovider`.
  Record the optional OpenSpiel skip explicitly.
- Separate self-review from implementation and label it as same-investigator
  review. New proofs remain pending external audit until actually checked.
- Publish only validated scope by ordinary children on the publication
  lineage. Never push private master, force-push, --all or --mirror.

## Current status

Claude externally validated D1/D2, M13/M14 and the complete finite-toy lower
bounds on 2026-11-16. Round11 E0 freshly passed 262 tests and one optional
OpenSpiel skip, 49.07s pytest; its startup-inclusive output interval was
53.910273s. The later full local working-tree gate passed 267 tests and one
optional skip, 67.91s pytest and 70.0881776s wall. Those local inventories
include private work; the curated public tree has its own pre-push test receipt.

The manuscript and ledger now agree on 11 quantitative groups. C10/D1 and
C11/M13 were the two groups omitted from the original 9-group derivative
because their external gates were open; both gates are now cleared.

E5 separately confirmed both feasible upper policies by fresh forward replay
on every one of the 369,600 deals per regime. This is self-validated (Codex),
not a new external upper-replay verdict. Portable private-information policy
maps and per-deal integer score vectors are included for reproduction.

D5 and the new NT execution packet remain local. The public audit/protocol
files describe their historical state, not a release of current local data.
The full private ancestry, local logbook and third-party PDF are excluded.
No existing core/policy file was changed in this round.

## Results so far

- The welfare identity is W=40+n−10M−U; the hook gives the sharp global
  ceiling W≤30+n. These are exact statements, not sampling estimates.
- D1's revealed-hero minus own/public surplus-share contrast is
  0.369315 [0.315244,0.424218] and 0.341204 [0.289874,0.394787], each n=1,000
  paired deals, 95% CIs. Scope is n=5, fixed TA+v2 hero/bids and K16 per active
  decision in the implemented sampler. No optimal-coalition or human claim.
- D2's fresh ModelBidder−guide score contrast is +5.05950±0.81963 points/game,
  n=4,000 paired games, 95% CI. This is the whole bidder intervention with
  fixed guide play, not oracle error or human-learning evidence.
- M13 gives exact optimization bounds [446669/73920,574247/92400] (trump)
  and [213259/30800,109709/15400] (NT), each over all 369,600 ordered deals.
  The certified information gaps are 25819/369600≈0.070 and 421/30800≈0.014
  hero points. They establish strict cost and nothing about material magnitude;
  neither interval solves the hidden optimum or extrapolates to 52-card play.
- M14 permits pure-team sufficiency against fixed non-team policies, with
  own/public histories and random tapes independent of chance/non-team tapes.
  It is not a strategic-adversary team-maxmin or multiplayer CFR theorem.

Other reviewed results and retained limitations are in EVIDENCE.md and the
task-level STATUS/review files. No novelty claim follows from the bounded
related-work review.

Fresh curated-export suite: 262 passed, 1 optional OpenSpiel skip; 28.07s pytest, 29.118s wall. See PUBLICATION_TESTS_2026-11-16.json for the tested candidate and complete output.

## Next steps

1. Extend the primary-source literature/reproduction audit before submission.
2. Independently cross-check the local D5 proof/implementation and NT packet
   before any later release. Preserve frozen raw data and declare fresh seeds
   for new variants; do not tune against completed confirmation outcomes.
3. Playtest the existing guide with humans; no human benefit has been measured.
4. Study stronger finite-team bounds while retaining fixed-policy scope and
   the distinction between unilateral BR residuals and joint optimality.

## Session log

| Date (ET) | Session | Outcome |
|---|---|---|
| 2026-11-16 | Round11 audited release | Fresh local test gates; externally cleared M13/M14 and D1/D2 scopes; 11-group manuscript reconciliation; separate exact feasible-upper replay. New empirical packets remain local; publication ancestry stays separate from private master. |

## Published addition — 2026-11-21: ML-track audit verdicts and N17

`CLAUDE_AUDIT_2026-11-20.md` records an external audit of the local
machine-learning track (round12 N-series). Each verdict was reached by
independent recomputation over the raw arrays rather than by re-running the
task's own analyzer, and the two new proofs were re-derived by hand. N9, N10,
N12, N13/M18, N15/M19 and N11/M17 all passed; M18 and M19 are validated proofs;
N12 required one reporting change, which was applied locally.

`engine/experiments/round13/` publishes N17, which answers the obvious
objection to that track's main negative result. Stratifying 1375 exactly
enumerable contexts by the spread of their true action values leaves 224 where
the two legal actions genuinely differ, and the exact conditional-product
projection of the true posterior incurs **zero** one-step decision regret on
every one of them. A uniform belief on the same contexts does lose points in
three of the four conditions, so the measurement has power; the fourth
condition has none and its zero is excluded from the evidence. These are exact
enumerations over complete finite context sets and carry **no sampling
confidence intervals**.

What is still withheld, and why: the round12 task folders themselves, their
model weights and raw caches (about 2.6 GB), and the workshop paper draft. The
paper is task N7, which has not been externally reviewed, and N5, N6 and N4
also remain pending. The round12 export and licensing gate is still open. As a
result `engine/experiments/round13/N17/` reads input arrays that are not present
in this public tree, so it documents and verifies a result here but is not
reproducible from this tree alone. Integrity receipts retain absolute local
source paths, as elsewhere in this repository, because rewriting them would
break hash provenance.

### 2026-11-21 addendum: N19

`engine/experiments/round13/N19/` asks why N17's regret is zero and answers it.
Bounding the action-value difference over the entire polytope of beliefs that
match the true posterior's card-holder marginals, with no family restriction,
**zero of the 224 decision-relevant contexts admit a marginal-consistent belief
that strictly prefers the inferior action**; 215 are strictly identified by
those marginals and the other 9 reach exact indifference, where an adversarial
tie rule would cost 48/77, 910/317, 12/47 and 66/205 hero points per unit reach.
Exact linear-programming bounds with exact rational vertex certificates; no
floating LP status is accepted as a feasibility or sign certificate.

### 2026-11-21 addendum: the audit-cleared round12 ML track is now published

`engine/experiments/round12/` now contains the round12 tasks that carry a
recorded external-validation verdict: M0 through M10, N0 through N3, and the six
packets cleared by the 2026-11-20 audit (N9, N10, N11, N12, N13, N15). The
per-task verdicts, what is withheld and what is omitted from each published task
are listed in `engine/experiments/round12/PUBLISHED_SCOPE.md`, which replaces the
private working copy's BOARD and REVIEW files for the published scope. The
round12 entries of `engine/math/NOTES.md` now include M15 through M19; M18 and
M19 are validated proofs.

Still withheld: N4, N5, N6 and N7 (no external verdict; N7 is the workshop paper
draft, so the draft is withheld with it), N14 (complete and separately verified
but with no independent external verdict), N16 (code only), and round13's N18
(its results quote N4's interval). Also withheld everywhere: neural model
weights and `data/` caches, about 2.6 GB across the round, and the bulk
per-block result trees of the six tasks whose results exceed 10 MB. The exact
records the 2026-11-20 audit rests on — N11's certificates, N12's integer action
tables, N13's rational certificates and N15's enumeration — are published in
full. Some published tasks can therefore be read and checked but not re-run end
to end from this tree alone.


## Published addition — 2026-11-28: the boundary track's audit is complete, and the payoff tables are independently re-derived

Two external audits are recorded here. `CLAUDE_AUDIT_2026-11-27.md` covers the
round13 boundary track (R0 and N20 through N29) and the proofs M20 through M24;
`CLAUDE_AUDIT_2026-11-28.md` covers the two remaining tasks and closes the one
weakness the first audit left open. Every verdict was reached by recomputation
from the saved arrays with readers written for the audit, importing none of the
task code and rerunning no task verifier.

### The payoff tables are no longer a single point of failure

Every exact result in rounds 12 and 13 rests on tables of integer scores
Q(w,a): the hero's final round score for each hidden world and legal action,
under a fixed private heuristic continuation. Until 2026-11-28 those tables had
only ever been checked against structural invariants, which catch a corrupted
table but not a subtly wrong rule.

`engine/experiments/round13/AUDIT_2026-11-28/rederive_payoffs.py` is a second
implementation that shares no code with the `judgement` package or with any
round12 or round13 task module. It writes out for itself the toy rules (deck
layout, follow-suit legality, the trump-then-led-suit trick comparison, the
dealer hook, exact-hit scoring), the 20-byte context decoder, the
structural-world enumeration from the hero's hand and the observed voids, and
the fixed target-aware continuation including its trick-win probability and
tie-breaks. It then recomputed every stored entry.

**778,644 integer entries over 1,951 tables, zero mismatches:** N22 all 64
multi-step contexts (113,060), N27 all 256 (463,102), N12 all 1,375 one-step
tables (49,126) and 256 sampled N31 held tables (153,356). Coverage is complete
for the first three — every stored array in those trees. The stored world-hand
arrays, owner matrices, unseen-card lists and legal-action lists reproduced
exactly as well, and four deliberately corrupted inputs were each detected
(`negative_controls.json`). These are exhaustive integer recomputations over
fixed finite sets and carry **no sampling interval**. The earlier wording
"checked by invariants, not re-derived from the engine" is retired.

### N30 — equal-CPU policy games (validated with changes)

`engine/experiments/round13/N30/` publishes the first full-game test of the
belief-in-search question at matched compute. One hero in seat g mod 4 against
three target-aware opponents over the full 25-round ladder, searching by PIMC
MaxN over K=16 resampled worlds, on non-forced decisions with at most three
cards in no-trump rounds — and playing the heuristic elsewhere, so the arms are
identical away from searched decisions. Process CPU, predeclared as the
governing clock before any draw, is matched per decision by an independent
pilot.

The primary contrast C−B (learned proposal against the uniform-proposal
bid-likelihood sampler, same target) is **−0.2966667 [−0.8512573, +0.2579240]**
on the screen stage and **−0.5600000 [−1.1194044, −0.0005956]** on the
confirmation, n=300 paired games each, four-seat stratified
Welch–Satterthwaite t95. The predeclared rule requires both intervals on one
side of zero, so the reading is **no replicated difference** — not an
equivalence claim. The contrast is CPU-matched at game level in both stages
(C/B 1.0211 [1.0096, 1.0326] and 1.0205 [1.0089, 1.0321]), and the learned
proposal's effective sample size is far lower, about 140 against 530. A
secondary contrast, searching with the learned belief as the target rather than
as an importance proposal, is above zero in both stages (+0.803 [+0.287,
+1.319]; +0.533 [+0.0002, +1.066]); three secondary contrasts were tested
without correction and the confirmation bound is marginal, so it is a weak
indication only.

The audit read every per-game record and **all 13,690 per-decision records at
full depth** and found 0 problems. It also confirmed that the protocol's
pre-data amendment sits inside the freeze commit itself rather than being added
later, so the primary rule was not reinterpreted after the confirmation
interval came back close to zero. Two corrections were applied: the run is
**1,806 games** (1,800 of them scientific), not the 5,400 first written, and the
primary's confirmation sign is decided by six ten-thousandths of a point and
should not be leaned on.

CPU matching is not wall-clock matching, so no latency claim follows. One
shared-load host, one hero against three target-aware opponents, no-trump search
on at most three cards.

### N31 — matched learners at the boundary (validated with changes)

`engine/experiments/round13/N31/` asks whether a trained belief can exploit the
boundary the exact results locate. Three learners share an encoder, an
optimizer and their data: a product belief trained on card-holder marginals
(A), the same family trained on the joint posterior likelihood (B), and a
four-component mixture of products trained on the joint likelihood (C), five
seeds each, on 8,000 training keys split by own hand so that no hand straddles
two splits. Every key id used by the earlier exact tasks — 447 of them — is
excluded, and the known counterexamples are never seen.

The predeclared primary, mean exact decision regret C−A on decision-relevant
held keys, is **−0.01633 [−0.04243, +0.00977]** on the screen (283 keys, 17
hands) and **−0.03251 [−0.05885, −0.00618]** on the confirmation (336, 26),
own-hand cluster-robust t95: **no replicated difference**. B−A and C−B likewise
do not replicate, though both the richer objective and the richer family trend
the expected way in every column.

The more useful finding is the size of the error. The learners' mean regret is
**0.086 to 0.119** against **0.011 and 0.018** for the ideal product belief on
the same keys, with wrong choices at 3–4% against 5/283 and 3/336, and joint KL
of 0.85 to 1.11 nats. A uniform belief is worse still (0.272 [0.038, 0.505];
0.256 [0.077, 0.435]), so the measure has power. Fitting a belief **per key**
reaches mean KL 0.378 for the product family and 0.014 for the mixture family on
the same held keys, so the mixture family can represent these posteriors almost
exactly and an amortized learner of either family sits roughly a factor of three
from its own family's floor. **At this scale, learning error is 5 to 10 times the
effect the boundary creates.**

The audit re-forwarded all **2,048 held keys across all 15 fits** from the raw
weight tensors with an independent forward pass and exact rational regret; all
30,720 choices, regrets, KL values and marginal errors matched, with 0 problems.
It confirmed the pre-fit correction precedes every fit and that the excluded ids
and known witnesses are absent from every split. One reporting correction was
applied: "a per-key fit reaches KL 0.03" is a statement about the **mixture**
family, and the product arms' own family floor on held keys is 0.378, so
amortisation rather than family capacity accounts for most of their gap.

**Every one of the 15 fits selected the top epoch of its {10, 20, 40} grid with
validation loss still falling.** The grid was frozen before the data and was not
extended afterwards, so this comparison is between under-trained pipelines and
supports no convergence or capacity conclusion. `round13/N32/PROTOCOL.md`
predeclares the follow-up that asks whether that gap is a budget artifact; it
has drawn no seeds and run no compute.

These are results on one toy no-trump condition under a fixed private
continuation, with amortized learners over observable features and few held
hands. They are not prevalence estimates, not 52-card results and not game
scores.

### What is withheld here

Round12's N4, N5, N6 and N7 still have no external verdict and stay local, and
round13's N18 stays held because its results quote N4's interval. The paper
draft is local. N30's 276 MB of per-decision proposal arrays and N31's 46 MB
per-key data cache are excluded as regenerable bulk, following the convention
earlier rounds set; N30's per-decision metadata, which records each decision's
choice, scores, timings, diagnostics and the SHA-256 of its array file, is
published in full, so the published tree can be read and checked but the
sampler arrays themselves cannot be re-verified from it alone. N31's 15
trained weight files are published (4.3 MB), unlike round12's weights,
because they are the direct evidence the audit re-forwarded: the N31 result
can be recomputed from them once the per-key cache is regenerated from the
frozen corpus and the published selection.
