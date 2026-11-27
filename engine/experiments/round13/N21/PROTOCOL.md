# N21 — exact decision-safe marginal calibration radii

Predeclared 23 November 2026, before new radius outcomes. Start only after
N20 supplies complete primal-dual certificates for N19 or clearly identifies
its uncertified subset. Preserve all prior tasks and the unused N16 draft.
This reframes the one-step N16 question toward incorrect marginals: matching
correlations cannot improve a decision already identified by exact marginals.

## Population and exact primary

Use ALL 224 fixed N19 decision-relevant contexts. For each, let P be the
uniform reaching posterior, F its full structural support, and g(w) the
integer advantage of the true-optimal action over the inferior action.
Let M encode ALL card-holder marginal indicators and b=M.P. Define

    radius = min epsilon
    subject to q>=0, sum q=1,
               |M.q-b| <= epsilon componentwise,
               g.q <= 0, epsilon>=0.

This is the smallest holder-marginal L-infinity error that can reach a tie
or worse preference. It is dimensionless, not a KL or score interval.
If every g(w)>0, no belief can reach a tie: report infinite radius with the
exact pointwise dominance certificate, not an LP failure or a finite cap.
If min g=0, strict reversal is impossible but a tie can be reached. If min
g<0, the tie radius is also the infimum distance to strict reversal; reaching
that infimum need not itself give a strict reversal. Do not conflate these.

PRIMARY per condition: minimum positive finite radius among contexts with
min g<0 (a genuine wrong-belief alternative exists), and complete counts of
zero/positive/infinite radii. Report ALL per-key exact endpoints/witnesses,
unweighted median finite radius and reach weights; no sampling CIs for this
complete deterministic subset. If a category is empty, report that, never
extend the context pool. No RNG, seeds, fits or new chance, no population
prevalence or 52-card guarantee.

## LP and certificates

Convert both sides of each marginal inequality and the action inequality
to equalities with nonnegative slack variables; q, epsilon and slacks are
nonnegative. Retain exact normalization. Minimize epsilon. Use the N20
proposal/reconstruction machinery and accept ONLY exact primal feasibility,
full dual feasibility and zero primal-dual gap. Save the attained belief,
exact changed marginals and value gap. Check full constraints, not merely
the positive support. Uncertified/inconsistent cases stay reported and
excluded from certified summaries; no tolerance tuning or reclassification.

## Secondary diagnostics and limitations

- Separate strict pointwise dominance, weak pointwise dominance and cases
  with both signs across worlds. N19's non-vacuity controls stay visible.
- Count N20 moment intervals that determine the entire advantage value
  versus merely preserving its sign. These are different mechanisms.
- For the frozen N9 models already evaluated by N12, compute joint-Q holder
  marginals on these SAME keys and their maximum absolute marginal errors.
  Compare these with the exact radius and the saved integer decision regret.
  This is a descriptive known-benchmark numerical screen, not fresh model
  selection or replication. Use a fixed1e-10 buffer for floating comparisons;
  no rigorous interval enclosure of learned exp/log arithmetic is claimed.
  A screen-positive decision also lies outside the absolute1e-10 numerical
  action-tie region used by the frozen N12 decoder. Keep the calibration
  condition and decoder-tie flag separately; failure of either is not a
  prediction of an actual error. Across the five frozen optimizer seeds,
  report paired joint-minus-marginal screen-coverage fractions with t95%df4
  intervals, descriptive/unadjusted and optimizer-only on these same keys.
  A zero radius supplies no positive safety neighborhood. Pointwise-dominant
  contexts are safe for all beliefs independently of a calibration estimate.
  Keep all failures/adverse outcomes; no learned model is refitted.

Predeclare source/input hashes and fresh absolute stop (<=one hour), one
worker, per-key checkpoints. Independently written verifier reconstructs the
LP from raw owner arrays/action scores, checks all exact primal/dual/gap
certificates, dominance alternatives and aggregates, then independently
replays the numerical screen. New bound interpretation/proof notes pending
external audit, standard LP duality not claimed novel. Everything local.
