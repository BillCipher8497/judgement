# Codex review and continuation — 23 November 2026

All new findings below are **local, pending Claude external review**. Separate
readers were written and run by Codex; this is not independent external validation.
No new commit or push was made. Existing published results are not silently rewritten.

## Findings and checks

1. **R0: N14 replay passed.** The frozen separate N14 reader checked all
   34,656 contexts, 20 fits and 480 candidate selections, including private
   reach, seeded prefixes, rewards, split integrity, model forwards and gates.
   Verification outputs were redirected to R0; original science was read-only.
   The primary gate failed and zero games ran. This is a scope failure, not
   a measured zero game effect. Replaying old seeded tapes is not a new draw.
2. **N20: an exact global-optimality gap in N19's artifacts is closed.**
   Feasible rational vertices alone do not prove global LP optima. All 448
   endpoint values now have exact feasible primal and dual witnesses, all-column
   dual inequalities, and zero objective gaps. A separate Fraction-only reader
   checked them; a further reader checked all 448 original primal vertices.
   No old values changed: 215 of 224 contexts strictly identify the better
   action; nine admit a tie; none permits a strictly wrong preference.
   Exact identification of the entire numerical advantage holds in 212,
   which is stronger than identifying only its sign.
3. **N21: exact calibration radii and a benchmark-power limitation.** Among
   all 224 one-step decision-relevant contexts, 77 have infinite radius by
   pointwise strict dominance, nine have zero radius, and 138 have positive
   finite radius. Only 15 permit strict wrong preference under *any* structural
   belief, even after releasing the marginal constraints. The other 209 are
   pointwise weakly or strictly dominated comparisons. This does not make all
   224 action-indifferent under the true posterior; it limits the power of this
   benchmark to expose belief-induced strict errors. Minimum positive radii
   among strict-reversal alternatives are 5/22 (small NT), 1/20 (large trump),
   1/4 (large NT); small trump has no such alternative. All 224 certificates
   were separately checked. On the fixed old model grid, all 13,440 decisions
   and 24 optimizer-seed coverage contrasts were separately checked: 10,006
   screen-positive decisions have no wrong action. Screen failure predicts
   nothing by itself. All null/unadjusted contrasts remain in RESULTS; e.g.
   large-NT summary-MLP80 joint-minus-marginal coverage is +0.0100
   [-0.0496199881, 0.0696199881], n=5 paired optimizer seeds, t95% df4.
4. **N22: exact marginal-preserving multi-step counterexamples exist.** The
   fixed 64 known three-card contexts contain 19 true decision-relevant cases.
   Three allow a unique inferior action to win under an arbitrary belief with
   exactly correct holder marginals. Four action witnesses were exported:
   true regrets 60/31, 6/13, 341/67 and 473/67 hero points. The continuation
   fixes private TA for every player, including the hero's later actions;
   it is not an optimized belief-adaptive private best response or PIMC.
   The separate reader re-enumerated all 64 reach supports, manually replayed
   113,060 integer world/action payoffs, and checked all 25 inferior-action
   max-margin LPs. A third algebra-only reader checked all four full-world
   witnesses. This is a finite existence result, not prevalence, a learned
   model gain, or a causal comparison of card counts.
5. **N24: qualified numerical product-oracle null.** On all 64 N22 contexts,
   both fixed fitting procedures select zero-regret actions on all 19 relevant
   cases. Each procedure retains 16 solver-status failures, 24 marginal-error
   threshold failures and six ambiguous relevant action margins. Both fits
   stop before the smaller iteration cap, so the larger cap is nonbinding,
   not an independent replication. A separate no-optimizer reader checked all
   128 saved fits and exact true regrets. No ideal I-projection theorem follows.
   N22 does not establish that a product family or a neural student fails.

All enumerated counts/rational LP bounds above concern fixed complete subsets;
they have no sampling CI. Optimization-seed intervals describe optimization
variation only, not fresh-hand uncertainty. N17's projection fits likewise are
numerical candidates: exact game payoffs must not be confused with an exact
certificate of numerical optimizer optimality.

## Gates and publication

Literal engine gate: `python -m pytest -q -p no:cacheprovider`:
**283 passed, 1 skipped in 93.60s**, wall 95.7528723s, exit 0.
Receipt: round13/session20261123/full_tests.json, stdout and stderr alongside.
Standalone scientific checks above are separate from the engine test inventory.
Only report/layout/documentation updates followed the gate.

No core, existing policy, frozen source/data/model, N0, test or dependency edit.
One Judgement worker ran serially with fresh absolute cutoffs and incremental
records; unrelated services were untouched. No new stochastic seed namespace
was consumed by these derived exact/numerical studies. Historical reserved
N16/N18 bases remain reserved, not reassigned. Both AGENTS copies are identical.

## Next tasks

N25 comes first: obtain a rigorous optimization-error-to-decision certificate
for the numerical product oracle, without dropping boundary or tie cases.
N23 proposes matched-state equal-time sampler calibration with corrected C-arm
L/q diagnostics, fresh collision-checked seeds and a new protocol. Neither is
launched. N4/N5/N6/N7 and this whole new batch still need external verdicts.
See round13/HANDOFF_CODEX_20261123.md and each task's RESULTS/STATUS.
