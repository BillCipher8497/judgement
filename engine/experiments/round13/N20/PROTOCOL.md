# N20 — exact optimality certificates for the N19 moment bounds

Predeclared 23 November 2026, after inspecting the N19 implementation but
before constructing or checking new dual solutions. N19's saved vertices
certify feasibility and attained objective values. Those checks alone do
not prove global extrema. This task supplies the missing dual inequalities
or reports that an endpoint is not certified. No change to N19 frozen files.

Use ALL 224 N19 contexts, both endpoints (448 cases), with exactly their
existing structural owner arrays and integer N12 action tables. No new
selection, chance, RNG, seeds, fitting or games. These are known finite
contexts, not a new-hand replication; no sampling interval applies.

For each transformed minimization problem min c.x, A.x=b, x>=0, reconstruct
the saved N19 primal vector exactly. Independently solve the same floating LP
only to propose an equality-dual vector y. Accept an endpoint ONLY if all of
the following hold in Fraction arithmetic:

1. x>=0 and A.x=b against ALL original constraints.
2. A^T.y<=c against EVERY structural world, not just the primal support.
3. c.x=b.y exactly (zero primal-dual gap).

For the maximum endpoint use c=-d and reverse the reported sign. Weak
duality then proves global optimality, rather than assuming a returned LP
vertex is optimal. Dual variables are unrestricted; reduced costs are >=0.

Proposal reconstruction is fixed now: round each floating dual to a rational
with denominator<=10^6; if exact tests fail, solve its complementary-slackness
equalities on the stored positive primal support with rational RREF, choosing
free coordinates from the same rounded proposal. Test every inequality and
gap again. If this fails, report UNCERTIFIED; do not change tolerances,
denominator bounds, data or claimed extrema to obtain a pass.

PRIMARY: count of all 448 published endpoint values with complete exact
primal-dual optimality certificates. Also independently reproduce the 215
strict/9 weak/0 strictly-wrong classification and exact tie-cost fractions.
If any endpoint differs or is uncertified, withhold universal identification
claims for that context and document the discrepancy. No floating status
is an exact certificate. A negative-control LP with a feasible nonoptimal
primal MUST be rejected, as must an infeasible dual.

Freeze protocol, solver/checker sources and all input hashes before compute.
One worker; fresh absolute one-hour stop, checkpoint each endpoint. Separate
checker imports neither SciPy nor the primary certificate checker: rebuild
the constraints from raw data, recheck every Fraction inequality/equality,
classification and all fractions. New exact certificates remain local for
Claude's cross-check; mathematical conclusions are conditional on the
previously audited game tables/posterior. No novelty or general game theorem.
