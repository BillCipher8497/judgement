# Decision-safe marginal neighborhoods

Status: finite derivation and new computed certificates **pending external
audit**. Standard LP duality and continuity, no novelty claim.

For a true-optimal action with world-wise advantage g, let epsilon* be the
minimum maximum absolute holder-marginal error among normalized nonnegative
beliefs q satisfying g.q<=0. If a belief's error is strictly below epsilon*,
it cannot satisfy that last inequality, so it strictly prefers the true
optimal action. At epsilon* a tie may occur; the tie rule remains relevant.
This is a sufficient condition, not a necessary one: exceeding the radius
does not imply a wrong action.

All worlds have g>0: no belief ties, so the radius is infinite, certified
pointwise. All g>=0 with some zeros: a wrong strict preference is impossible
for ANY belief, but ties can occur. Some g<0: mixing a tie-attaining q with
a point mass at a negative-g world gives a strict reversal with marginal
distance converging to the tie radius. Thus the latter is the infimum
distance to a strict reversal; it need not be attained by a strict reversal.

The standard-form LP's explicit positive/negative marginal inequalities
enforce the L-infinity norm. A feasible q supplies an upper witness; exact
dual feasibility and zero gap supply the matching global lower certificate.
The separate reader checks both against raw world/card/action arrays.

This does not say the marginal values are known in a deployable game. The
toy benchmark uses an exact posterior to audit what a learned model would
need to preserve. The learned exp/log computations in the optional screen
are floating approximations with a declared buffer, not rigorous numerical
enclosures or new sampling inference. No full-game or 52-card theorem.
