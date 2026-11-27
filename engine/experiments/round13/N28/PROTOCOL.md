# N28 — process-CPU budget feasibility, NOT wallclock matching

Predeclared 23 November 2026 before N28 draws. Local pending external review.
Preserve N26 calibration failure and undrawn game reservations. New estimand:
process CPU seconds, not elapsed wall seconds. NO policy games in this task,
even if CPU gates pass. A future CPU-budget game protocol would be separate;
CPU success never clears N26's wallclock gate or implies latency matching.

Same independent-pilot design as N26, but pilot stops at0.100 process CPU
seconds including setup/draw/L, batches16,min1,max2048. Main uses a fresh
stream and exactly archived pilot batch count, with a fresh sampler setup.
Count all pilot/main CPU and wall costs separately, including normalization/
resampling; loading frozen models once is outside per-decision timings.
Single worker and BLAS/OMP/MKL thread env1; process CPU covers all threads,
not a claim that elapsed time equals CPU. Main proposal distribution conditional
on N is unchanged; no iid/unbiased posterior assertion about finite SIR.

B uniform structural proposals weighted L, C frozen N1 capacity-conditioned
product q weighted L/q, epsilon0.02,K16. No target change/reset/fallback.
Candidate bases2530M calibration8 baseline games,2540M validation16; domain
0x4e58. Collision-check recorded roots/states and whole-integer base tokens
before draws. Deal base+g,hero g%4; controller phase roots
[base,domain,g,round_index,stream] with0pilot/1main/2resample, paired methods.
First eligible hero non-forced <=3card decision in actualNTrounds4,9,14,19,24.
Missing rounds remain missing, no replacement. Models and prefix same as N26.
Rotate B/C order by(g+snapshot_index)%2. All counts/fixed settings unchanged
after outcomes, no CPU budget enlargement to chase matching.

Primary: independent validation source-game ratio C/B total sampler CPU cost,
mean in[.90,1.10] and nominal t95%df15 interval within[.80,1.20],no pilot caps.
Calibration uses identical gate with n8/df7. Report both, don't discard failed
calibration. Secondary paired source-level wall ratios and output-world diversity,
n and t95%CIs; one shared-load host, not arbitrary temporal-dependence coverage.
No decision-level pseudo-replication, no score/win intervention or estimate.

Source/model freeze before data; raw pilot/main proposals,L/q,weights,counts,
CPU/wall phase times,indices/ESS/unique worlds and public snapshots saved each
decision. A new output-only adapter of the frozen N26 separate reader checks
every density/weight/main fixed-N replay/firstness and CPU CI/gate, then a
separate scalar path checks wall CIs. It must write ONLY N28, rename legacy
games-gate field to CPU-gates, and explicitly authorize NO games. Shared frozen
model/likelihood/engine definitions, not external validation. Deterministic
clock controls verify CPU cost unit and wall reporting before draws.

Fresh absolute UTC caps before long jobs, incremental checkpoints, one worker;
unrelated jobs untouched. All failures/nulls local, no frozen/core/policy/N0/
model/dependency edits, no commit/push.
