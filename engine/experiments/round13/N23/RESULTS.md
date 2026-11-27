# N23 — corrected-proposal matched-state calibration

**Local pending Claude external review. No game-performance intervention.**

Each B/C comparison uses the same detached own/public observation, common proposal/resampling root tapes and rotated execution order. B weights uniform structural proposals by L; C weights the frozen N1 product proposal by L/q, targeting the same declared smoothed bid-likelihood law. ESS is computed from actual corrected weights, not a weight-one surrogate. No adaptive resets or silent fallback is used.

Calibration uses eight source games, independent validation another eight if the fixed calibration gate passes. Within-source snapshots are clustered; no decision-level pseudo-replication. Timings are conditional on this machine and shared unrelated load, with frozen model loading outside timing. Search is unrun/null during calibration and separately timed on validation only. Sampler-time matching is not a claim of equal full-game compute.

| calibration C M | C/B source-game sampler ratio [95% CI] |
|---|---|
| 16 | 0.72330351 [0.41264506, 1.033962], n=8 source games, paired t95% df7 |
| 32 | 0.71071863 [0.46280424, 0.95863301], n=8 source games, paired t95% df7 |
| 48 | 0.85151867 [0.36751467, 1.3355227], n=8 source games, paired t95% df7 |
| 64 | 0.66459432 [0.34068077, 0.98850787], n=8 source games, paired t95% df7 |
| 96 | 1.0303495 [0.63035927, 1.4303397], n=8 source games, paired t95% df7 |
| 128 | 1.0118938 [0.75534231, 1.2684454], n=8 source games, paired t95% df7 |
| 192 | 1.0250736 [0.39750601, 1.6526412], n=8 source games, paired t95% df7 |
| 256 | 1.1445637 [0.63967562, 1.6494517], n=8 source games, paired t95% df7 |
| 384 | 1.4153446 [0.7891237, 2.0415655], n=8 source games, paired t95% df7 |
| 512 | 1.3658172 [0.92339063, 1.8082438], n=8 source games, paired t95% df7 |
| 768 | 2.3063933 [1.436803, 3.1759836], n=8 source games, paired t95% df7 |
| 1024 | 2.1606724 [1.3340944, 2.9872505], n=8 source games, paired t95% df7 |

Selected M=128; calibration gate passed: **True**. Grid/window were not widened.

Independent equal-sampler-time gate passed: **False**. Ratio: 0.65703356 [0.35266514, 0.96140199], n=8 source games, paired t95% df7.

Primary distinct-output-world C-minus-B contrast: **-3.40625 [-4.1823283, -2.6301717], n=8 source games, paired t95% df7**.
Interpret as equal-time efficiency evidence only if the independent timing gate passes; otherwise this is explicitly an unequal-time diagnostic. No score or win improvement was measured.

| secondary validation C-B contrast | estimate [95% CI] |
|---|---|
| selected_distinct_worlds | -3.40625 [-4.1823283, -2.6301717], n=8 source games, paired t95% df7 |
| ess_fraction | -0.12209909 [-0.23702005, -0.0071781255], n=8 source games, paired t95% df7 |
| max_weight | 0.20214054 [0.15385865, 0.25042242], n=8 source games, paired t95% df7 |
| sampler_sec | -0.023869365 [-0.044442037, -0.0032966934], n=8 source games, paired t95% df7 |
| search_sec | 1.05825e-05 [-0.002636629, 0.002657794], n=8 source games, paired t95% df7 |
| total_sec | -0.023858782 [-0.046547764, -0.0011698009], n=8 source games, paired t95% df7 |
| proposal_distinct_worlds | -112.26875 [-124.51681, -100.02069], n=8 source games, paired t95% df7 |

All per-decision raw proposal masks, logL/logq/logweights, normalized weights, offsets/indices, distinct indices/worlds, ESS/maxweight, phase timing and missingness are retained. Index diversity and world diversity are different. These finite SIR output worlds are not asserted to be iid exact posterior samples. All intervals are unadjusted; only the specified validation output-diversity contrast is primary. The target is a fixed likelihood model, not the exact true private-policy posterior.

Separate verification rechecks raw hashes, capacity/void constraints, every corrected density with an independently written DP partition, likelihood weights, scalar ESS/resampling/diversity and all source-cluster means/CIs/gates. Frozen neural-factor and likelihood primitives are shared and timing values can only be audited, not exactly independently reproduced. External audit is still required. Seeds2410M/2420M, collision receipt and actual per-decision addresses are retained; only source games that ran count as consumed. No existing policy/source/model/core edits, no commit or push.

See LIMITATIONS_AND_REPAIRS.md for preserved failed preflight/CI receipts, corrected statistics provenance and ESS/timing limitations.


## Claude external audit (2026-11-27)

PASS-with-changes. Clock is wall (perf_counter), no pilot. Calibration gate was point-only; the M=128 CI [0.755, 1.268] would fail the validation CI rule. Grid non-monotone (M=64 0.66, M=48 0.85) and ratio statistic-sensitive (validation per-game mean 0.657, pooled 0.531): read the M=128 selection as noise-dominated. Zero policy games.

Full evidence: root CLAUDE_AUDIT_2026-11-27.md; auditor scripts in round13/AUDIT_2026-11-27/. Where this note conflicts with text above, this note governs.
