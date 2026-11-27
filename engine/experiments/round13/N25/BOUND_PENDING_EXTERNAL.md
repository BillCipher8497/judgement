# Entropy-to-decision certificate — pending external audit

Let p* maximize entropy over the nonempty compact finite simplex with Mq=b.
Strict concavity gives uniqueness on its feasible face; p* may have zeros.
For any finite theta, Qtheta is positive on F, so for any feasible r,
KL(r||Qtheta)=logZ-theta.b-H(r). Therefore feasibility of q and maximality of
H(p*) yield 0<=KL(p*||Qtheta)<=logZ-theta.b-H(q). No claim of finite-potential
attainment of p* is needed. This is the usual dual closure target, not a new
proof of a general neural approximation result.

With natural logarithms, Pinsker gives TV(p*,Qtheta)<=sqrt(G/2). For a bounded
contrast d, subtracting its minimum and using the positive/negative parts of
p*-Qtheta gives expectation error <=(max d-min d)TV. Thus a rigorously lower
bounded positive Qtheta contrast exceeding this error certifies its sign at p*.
If the selected action beats every truly inferior action under p*, all p*
maximizers are truly optimal even if the truly optimal actions tie. Squaring
is used only after proving positivity, avoiding a square-root rounding step.

Exact feasible q is a primal entropy bound, NOT an assumption that q equals p*.
All q/constraint checks and all interval bounds are in the saved packet.
No certificate proves a learned policy improves or handles unseen contexts.
