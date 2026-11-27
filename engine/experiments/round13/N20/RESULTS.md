# N20 — exact global optimality added to the N19 audit

**Separate Codex checks passed; new certificate packet pending external review.**

All 448 N19 endpoints now have exact primal feasibility, exact dual feasibility over every structural world, and zero primal-dual gap. All values match the previously saved endpoints. The 215 strict / 9 weak / 0 strictly-wrong classification is unchanged.

The original N19 reader checked exact feasible vertices and their values. That is valuable, but it does not by itself exclude a lower or higher unvisited vertex. N20 supplies the missing global bounds; it does not rerun or alter N19 data, sources or published values.

| condition | contexts / exact reach | endpoint optima certified | strictly identified | tie reachable | wrong preference reachable | entire advantage value identified | tie-cost bound |
|---|---:|---:|---:|---:|---:|---:|---|
| S2R4n2_t0 | 54 / 231 | 108 | 53 | 1 | 0 | 51 | 48/77 |
| S2R4n2_t-1 | 57 / 317 | 114 | 51 | 6 | 0 | 51 | 910/317 |
| S3R4n3_t0 | 53 / 235 | 106 | 52 | 1 | 0 | 52 | 12/47 |
| S3R4n3_t-1 | 60 / 205 | 120 | 59 | 1 | 0 | 58 | 66/205 |

These are complete finite-support certificate counts and rational bounds, not population estimates; no sampling confidence interval applies.

The table separates an identified action label from an identified numerical action-value difference. Matching marginals can preserve the optimal side even when correlations change the size of the advantage. The original claim concerns this fixed one-step decision, not all values, subsequent decisions or the 52-card game.

## Checks and files

The proposal solver is not trusted for its status alone. Every certificate stores a rational primal and equality-dual vector. The independent checker imports neither SciPy nor the primary certificate validator; it reconstructs all card-holder constraints, checks every world-wise dual inequality and exact zero gap, and verifies table-row/world ordering. A second reader rechecks all 448 original N19 primal witnesses. Analytical negative controls reject a feasible nonoptimal primal and an infeasible dual.

Code: exact_lp.py, study.py, run.py, verify.py, self_check.py, check_previous_vertices.py. Protocol and CERTIFICATE_NOTE.md explain weak duality. All individual endpoint certificates and source/input hashes are under results/. Exact commands, UTC deadlines and per-endpoint checkpoint cadence are in append-only STATUS.txt and launch receipts.

No new chance draw, optimizer fit, RNG namespace or game was used. The finite game/payoff/posterior premises remain inherited from the audited frozen packet. Same-investigator checks are not a new Claude external verdict; this new packet stays local pending that review. No novelty or generic game theorem is claimed.


## Claude external audit (2026-11-27)

PASS. All 448 endpoints re-certified (primal, dual over every world, zero gap) in exact rationals; 215 strict / 9 tie / 0 wrong unchanged. '215 strictly identified' is about the winning action; the full advantage value is pinned at 212.

Full evidence: root CLAUDE_AUDIT_2026-11-27.md; auditor scripts in round13/AUDIT_2026-11-27/. Where this note conflicts with text above, this note governs.
