# N26 — independent-pilot controller, then gated NT policy games

Predeclared 23 November 2026 before any N26 draws. All new scope local pending
Claude external. Owner authorizes independent execution; no external verdict
is implied. Preserve N23's independent timing failure, grid, raw and sources.

## Remedy and target

A global M was not stable across states/load. New controller: EACH decision
and method runs a discarded pilot for a fixed0.100seconds including its own
setup, in batches16, minimum1batch, maximum2048batches (32768proposals). Then
fresh independent main RNG draws EXACTLY the pilot's batch count, with a NEW
sampler setup, identical batching and all main likelihood computations. Count
pilot+main setup/draw/likelihood, normalization and SIR in sampler time; no
sleep/padding. Pilot and main proposals/weights/timings are saved separately.
No parameter fitting/threshold adjustment from N26 pilot outcomes.

Pilot chooses N, but main tapes are independent. Conditional on the observation
and N, main proposals have their declared fixed proposal law. This avoids
using a main-world-dependent wallclock stopping rule. It does not make finite
self-normalized SIR exact/iid posterior sampling. B proposals uniform structural
F with weight L; C frozen N1 capacity-product q with weight L/q, same smoothed
bid target epsilon0.02. K16 outputs, no resets or silent fallback. All pilot
cost is paid and included; this is an intentionally expensive controller,
not free or deployable compute-optimal calibration.

## Fresh namespaces and matched validation

Candidate bases:2430M calibration contexts (8baseline games),2440M independent
validation contexts (16games),2490M resource (2paired policy games),2450M screen
and2460M confirmation (64paired games EACH). DOMAIN0x4e56. All roots, root+five
child states and whole-integer textual base tokens collision-checked before
draws. Common roots pair methods, not identical proposal worlds. Deal root is
base+g; hero g%4. Snapshot proposal roots [base,DOMAIN,g,round,stream], streams
0pilot/1main/2resampling. Game roots [base,DOMAIN,g,99,decision_index,stream],
at most15active NT decisions. Every namespace is reserved, not all necessarily
drawn; never reuse N16/N18/N23 reservations. N27 selector bases2470M/2480M are
separately reserved/preflighted, not consumed until N27 follows N26.

Collect first non-forced baseline TA/ModelBidder hero decision with<=3cards
in actual NT rounds4,9,14,19,24 (sizes9,4,3,8,13). Missing rounds retained,
not replaced; require every source game has at least1snapshot. Same saved
observation for B and C; rotate order by(g+snapshot_index)%2. Models loaded
outside timing. No true opponent hand reaches controller/model inputs.

Calibration8 and validation16 are FIXED; no grid/selection/tuning. Each gate:
mean source-game C/B end-to-end sampler ratio in[0.90,1.10], nominal paired
t95% CI entirely inside[0.80,1.20], and zero pilot-cap hits. Infer at source-game
level, not decision level. Run independent validation even if calibration
fails, to document transfer, but comparative policy games require BOTH gates
AND separate structural/density/weight/independence/firstness checks to pass.
If either fails, NO resource/screen/confirmation games; completed timing
failure is not a zero score effect. No widening windows/budgets after results.

## Gated games and primary contrast

If both gates and separate checks pass, run2resource pairs on2490M. Exclude
their outcomes from science. Timing-only resource gate:2*max(pair wall seconds)
*128+300 <=5400seconds. If it fails stop; do not lower fixed scientific n.
If it passes run64screen then64confirmation paired full ladder games on fresh
2450M/2460M, hero g%4, against3ModelBidder/TA opponents. Hero bidder unchanged.
Both hero arms use TA+v2 outside non-forced NT decisions with original n>=3
and own remaining<=3cards. There use existing K16 MaxN scoring with new B/C
controller worlds. Thus this is an NT-only whole sampler/controller intervention,
not a global network/nonlinearity causal claim. Never change existing policies.

Primary C-minus-B total hero SCORE/game separately in screen/confirmation.
Secondary ties-as-win from totals, total sampler/search costs, sampler cost per
active decision and active counts. Balanced4seat strata. Mean contrasts and
95% Welch-Satterthwaite stratified paired t CIs (n64,16perseat); never use split
ties. Score-gain claim requires positive lower CI in BOTH stages; no win gain
claim unless likewise replicated. All nulls and adverse effects retained.
Fixed n, no significance monitoring or extensions. No game draws before gates.

Timing controller means seeds ALONE do not reproduce N; archive pilot counts
and observations for replay with FIXED saved N/main tapes. Hardware/load is part
of this intervention. Same-state sampler gates do not prove equal full-game
time: policy-dependent active counts/search can differ. Report actual game costs
and do not claim equal game compute if unmatched. No human/52-card optimality
or posterior accuracy claim from ESS/diversity.

## Verification, freeze and resources

Before data, deterministic proposal-target/duplicate-world controls plus pilot/
main RNG separation and fixed-count replay controls. Freeze new science sources,
old imported files and selected model bytes. Record raw pilot/main proposals,
logL/logq/logweights, N, offsets/indices, ESS/maxweight/unique worlds, phase times,
observations and explicit seed addresses. Separate reader audits every timing
decision, independent DP densities, likelihood/weights/SIR and all clustered
CIs/gates, then independently replays source traces for firstness. Shared frozen
factor/likelihood/engine primitives are explicit, not external validation.
Gated game audit: every trace legality/score/hook/totals/seat/ties, all decision
raw hashes/counts/weights and CIs; fixed saved-N action replay on g0,1,2,3 per
stage. Do not pretend rerunning wallclocks is a deterministic policy replay.

One worker, fresh absolute UTC stop before each long job, incremental save per
decision/game pair. Source/outcome mismatches halt; partial jobs stay partial.
No core/existing policy/N0/frozen-source/data/model edit. No commit or push.
