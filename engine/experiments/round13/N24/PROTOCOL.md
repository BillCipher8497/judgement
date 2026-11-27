# N24 — does the product oracle actually fail on the new continuation task?

Predeclared 23 November 2026, AFTER the N22 primary found three candidate
contexts with marginal-consistent inferior winners but BEFORE any product
oracle fit on these new payoff tables. Do not confuse an adversarial belief
counterexample with failure of a particular belief family or trained model.
Start only after N22's independent verification passes.

ALL 64 fixed N22 contexts are retained, including true-action-indifferent
ones; no selection of only positive counterexamples. No new chance, seed,
stochastic fit, game or old source/model modification. This is a deterministic
per-context PRIVILEGED numerical oracle, not a learned generalizing agent.

Use unrestricted card-holder log potentials theta, normalized over the exact
structural F, fit to the exact uniform-reaching posterior P. Objective:
logsumexp_F(theta.f)-theta.mu-log|R|, with analytic gradient E_Q f-mu.
Two fixed fits from all-zero theta for EVERY context:

- default L-BFGS-B: maxiter2000, gtol1e-12, ftol1e-16;
- tight L-BFGS-B: maxiter20000, gtol1e-12, ftol1e-16.

These are NUMERICAL oracle candidates; neither optimizer success nor small
gradient alone is an exact optimality certificate. Save theta, normalized
probabilities, KL, marginal errors, iterations/status and ALL choices. Never
label this a solved exact I-projection theorem. No post-outcome retune/restart.

PRIMARY per condition: number of positive true current-action regrets among
the decision-relevant N22 contexts, separately for both fits. Decode maximum
expected new fixed-private-TA continuation score, lower card on numerical
ties within1e-10. True regrets are exact fractions from the saved integer
tables, conditional on numerical decoding. No sampling CI applies to the
fixed subset or deterministic optimization.

Report choice stability, max marginal error and top-two action margins.
Numerical diagnostic threshold1e-8 for marginal residual and1e-6 for an
unambiguous action margin; violations are flagged, not dropped. All nulls,
adverse/unstable/ambiguous results and solver failures retained. If no regret
appears, conclude only that these two numerical product-oracle procedures
did not fail here, NOT that every marginal-consistent belief is safe (N22
tests that separately). If regret appears, do not infer a trained pair model
or full-game gain.

One worker, fresh absolute one-hour cutoff, per-context/per-fit checkpoints.
Separate no-optimizer reader rebuilds every factor energy, normalization,
moment residual, choice, exact regret and aggregate from saved theta/raw
arrays. Game/payoff correctness is inherited from N22's independently replayed
tables and hashes. New results local pending external review; no novelty.
