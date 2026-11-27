# N25 — certify the numerical product-oracle decisions

Proposal only; no optimization/data/seed reservation or run. Motivated by
N24: the numerical procedures choose correctly on the new contexts, but
several solver and moment-residual flags prevent claiming an exact ideal
projection result. Increasing a nonbinding iteration cap is not a remedy.

A possible route is a rigorous entropy primal/dual bracket. Construct an
EXACT feasible moment-matching distribution close to the numerical oracle
(with nonnegativity checked rationally). Its entropy gives a lower bound
on the maximum entropy; finite potentials give a log-partition dual upper
bound. A rigorously enclosed gap could bound distribution/value error and
certify action separation. The numerical exponential/log evaluation also
needs justified enclosures, not a claimed bound from a floating residual.

Before use, derive and externally check the precise entropy/divergence/
payoff-error relationship and correct direction of each inequality. Handle
zero-moment faces, true-optimal action ties and sparse/ill-conditioned
reconstruction explicitly. Preserve all N24 flags and results; do not edit
old theta values or promote a small gradient to an optimum certificate.

Alternative or later question: on a separately predeclared, demonstrably
powered context population, does the product projection actually incur
decision regret while a correlation-aware family avoids it? Only then is
a fresh-seed matched neural learner experiment an informative next step.
Do not consume N16's reserved namespaces or claim a new-hand replication
on the already inspected toy population. New protocol/budget/seeds where
stochastic, exact acceptance criteria, one worker and external release gate.
