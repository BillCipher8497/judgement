# N23 — matched-state corrected-proposal calibration and diagnostics

Predeclared 23 November 2026 before N23 draws. Local pending Claude external.
This task is a sampler diagnostic/calibration study, NOT a game-performance
experiment. Full-game comparative performance needs a new N26 protocol after
the calibration and target/implementation gates; no policy-score gain is tested.
Preserve N18's failed grid, raw logs and all old namespace reservations.

## Fixed population and seeds

Eight calibration source games on candidate base2410000000 and eight independent
validation source games on candidate base2420000000, checked against all recorded
address/state journals and all repository source-like base occurrences BEFORE
draws. DOMAIN0x4e53. Full default ladder ModelBidder/TA baseline; hero g%4.
Collect the first non-forced hero play with at most three cards in each actual
NT ladder round index4,9,14,19,24 (original sizes9,4,3,8,13). If a round has no
eligible snapshot it is missing, not replaced. Need at least one snapshot in
every source game for the clustered primary; report all missingness.
Only own/public detached fields reach the samplers, not true opponent cards.

Draw seed=base+g uses engine SeedSequence root and five children. Proposal tapes
use [base,DOMAIN,g,round_index,0], resampling tape [...,1], shared across methods
and proposal counts. This is CRN by common roots, not identity of worlds from
different proposal laws. Rotate arm order by(g+snapshot_index) mod armcount;
no randomized-order seed is silently consumed. Journal root+five child states.

## Methods, primary and calibration gate

B: uniform structural HandSampler proposals,M256, logweights logL, K16 systematic
resampling. C: frozen N1 conditional-capacity product proposal q, logweights
logL-logq, same smoothed bid-likelihood L (epsilon0.02) and K16. No P/H arm:
weight-one ESS is vacuous and changes the target. Same snapshot for every arm.
No adaptive batches, resets or silent fallback. Unexpected sampler error is a
scope failure, logged without replacing it with a different method/target.

Fixed C grid:16,32,48,64,96,128,192,256,384,512,768,1024. Select closest-to-one
mean calibration SOURCE-GAME ratio of snapshot-mean C sampler cost / B cost
(lower M breaks exact ties). Require selection point in[0.90,1.10]. No widening
grid or window after results. If calibration fails, no validation draws.

Independent validation runs only selected C and B. Equal-sampler-time gate:
mean paired source-game ratio in[0.90,1.10] AND its t95%df7 CI inside[0.80,1.20].
Primary efficiency contrast: validation source-game mean difference C-B in
number of DISTINCT OUTPUT WORLDS among16, n8 paired source-game means,t95%df7.
If equal-time gate fails, report the contrast as an unequal-time diagnostic,
not equal-time evidence. All nulls/failed gates retained; no extensions.
All other timing, ESS/proposals, maximum weight and diversity contrasts are
secondary/unadjusted with n and paired t95% CIs at source-game level.

Store every proposal world, logL/logq/logweight, normalized weight, resampling
offset and index, requested/effective M, actual method/target, zero resets and
fallbacks, proposal distinct-world count, selected distinct-index count AND
selected distinct-world count. Duplicate proposal indices are not the same as
duplicate worlds. Save all per-decision phase timings; initialization of frozen
models outside timing is explicit. Calibration times sampler only; search is
not invoked there and search_sec is null (not a measured zero). Validation
also times fixed existing MaxN _scores on the sampled K16 for B/C separately;
this is a secondary cost, not an equal-full-game-compute claim. No sampled
world is called an exact independent posterior draw.

## Checks and resources

Before data: deterministic finite enumeration verifies product partition and
importance target identity; reject bad normalization/target and duplicate-index
diversity controls. Freeze new sources, frozen imported sampler/policy/NN/bid
model sources and selected model bytes before draws. Separate reader rechecks
all snapshots, every proposal's structural consistency, independently evaluates
capacity DP partition/densities, re-evaluates L, scalar normalizations/ESS/
resampling and all game-cluster means/CIs/gates. Model and likelihood primitives
are shared/frozen; this is a separate Codex path, not an external investigator.

One worker; fresh absolute hard stop BEFORE preflight/main/verification,
checkpoint each source snapshot and each arm. At cutoff preserve complete
observations and mark incomplete; never stop unrelated jobs. No core/existing
policy/N0/frozen-source/data/model edits. Local pending review, no commit/push.
