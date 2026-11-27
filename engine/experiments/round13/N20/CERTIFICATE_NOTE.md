# What the new certificates establish

N19's exact rational vertices establish feasible beliefs with the reported
objective values. A feasible minimizing vertex alone is an upper bound on
the minimum; it cannot exclude an undiscovered lower-valued vertex. Being a
vertex and having a successful floating LP status do not close that gap.

For a standard-form minimization problem, every primal feasible x and dual
feasible y satisfy

    c.x - b.y = sum_i x_i * (c_i - (A^T.y)_i) >= 0.

If both sides have the same exact value, weak duality proves optimality over
the ENTIRE feasible polytope. It needs neither numerical tolerances nor a
claim that the reconstructed support is an optimal basis. N20 saves both
sides and checks every dual inequality in rational arithmetic. Its separate
reader reconstructs the constraints from the original owner arrays.

This is standard LP duality, not a new theorem or novelty claim. New computed
certificate files remain pending external review. The game values and
posterior-support premises are inherited from the previously audited frozen
packet and explicitly checked for structural row-order alignment.
