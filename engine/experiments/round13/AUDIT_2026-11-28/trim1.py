import sys
from pathlib import Path

P = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\paper\acg2027\main.tex")
s = P.read_text(encoding="utf-8")
before = len(s.split())

SUBS = []

# ---- Sect 1: Introduction, tighten the opening and the "what we do not claim"
SUBS.append((
r"""In full-size card games the assumption is hard to test, because neither the true
posterior nor the true action values are available, so every link in the chain
from belief to decision is itself an estimate. We instead work in reduced
versions of the four-player trick-taking game Judgement (Oh Hell) that are small
enough to enumerate. In them the reaching posterior, the payoff of every action
in every hidden world, and hence decision regret are exact integers or
rationals. This lets us ask a sharper question than ``do better beliefs help?'':
\emph{which properties of a belief does the decision actually read, and where
does that stop being enough?}""",
r"""In full-size card games the assumption is hard to test, because neither the true
posterior nor the true action values are available, so every link from belief to
decision is itself an estimate. We instead work in reduced versions of the
four-player trick-taking game Judgement (Oh Hell) that are small enough to
enumerate, where the reaching posterior, the payoff of every action in every
hidden world and hence decision regret are exact rationals. That lets us ask a
sharper question than ``do better beliefs help?'': \emph{which properties of a
belief does the decision actually read, and where does that stop being
enough?}"""))

SUBS.append((
r"""\paragraph{What we do not claim.} We make no novelty or priority claim; the
related-work map behind Sect.~\ref{sec:related} is bounded. The linear
programming and entropy arguments are standard; what is specific here is their
exact application to a real game's reduced versions. Every context set is a
fixed finite toy subset. Counts such as ``3 of 103'' describe those subsets and
are not prevalence estimates. Nothing extrapolates to the 52-card game.""",
r"""\paragraph{What we do not claim.} We make no novelty or priority claim; the
related-work map behind Sect.~\ref{sec:related} is bounded. The linear
programming and entropy arguments are standard; what is specific is their exact
application to a real game's reduced versions. Every context set is a fixed
finite toy subset, so counts such as ``3 of 103'' are not prevalence estimates,
and nothing extrapolates to the 52-card game."""))

# ---- Sect 2: rules and conditions
SUBS.append((
r"""\paragraph{Rules.} Judgement is played by four players. Each round every player
bids the exact number of tricks they will take; the dealer bids last and may not
make the bids sum to the hand size (the \emph{hook}). Players must follow suit;
a void player may play any card. An exact bid scores $10+\text{bid}$ and a miss
scores $0$. The full game is a 25-round ladder of 13 down to 1 and back up to 13
cards, with trump rotating through the four suits and a no-trump round.

\paragraph{Reduced conditions.} The exact experiments use two decks.
\textsf{S2R4n2} has two suits of four ranks and deals two cards to each of four
players, so all $8!/(2!)^4 = 2{,}520$ ordered deals are enumerable;
\textsf{S3R4n3} has three suits of four ranks and three cards each, with
$12!/(3!)^4 = 369{,}600$ ordered deals. Each is played with suit~0 as trump
(\textsf{t0}) and with no trump (\textsf{t-1}), giving four conditions. Bids
come from a fixed myopic hook-legal rule, and all players use the same fixed,
deterministic \emph{private} target-aware heuristic (TA): each sees only its own
hand and the public history.""",
r"""\paragraph{Rules.} Four players each bid the exact number of tricks they will
take; the dealer bids last and may not make the bids sum to the hand size (the
\emph{hook}). Players must follow suit, a void player may play anything, an
exact bid scores $10+\text{bid}$ and a miss scores $0$. The full game is a
25-round ladder of 13 down to 1 and back up to 13 cards, trump rotating through
the suits and a no-trump round.

\paragraph{Reduced conditions.} Two decks. \textsf{S2R4n2} has two suits of four
ranks and two cards each, so all $8!/(2!)^4 = 2{,}520$ ordered deals are
enumerable; \textsf{S3R4n3} has three suits of four ranks and three cards each,
with $12!/(3!)^4 = 369{,}600$. Each is played with suit~0 as trump (\textsf{t0})
and with no trump (\textsf{t-1}), giving four conditions. Bids come from a fixed
myopic hook-legal rule, and every player uses the same fixed deterministic
\emph{private} target-aware heuristic (TA), seeing only its own hand and the
public history."""))

# ---- Sect 3: the M19 exact-infimum digression
SUBS.append((
r"""On 256 preselected exact contexts,
rational witnesses certify strictly positive KL at 15. For one context the
infimum is known exactly \task{M19}: the moment face is the one-parameter family
$(\tfrac13-t,\tfrac13+t,\tfrac13-t,t)$, its entropy maximizer is $t=\tfrac19$, and
a positive-potential sequence with partition polynomial $Z(\epsilon)=9+8\epsilon+
6\epsilon^2$ attains the same limit, so the product-family infimum there is
exactly $\log 3-\tfrac43\log 2\approx0.174416$ nats and is not attained. Both
legal actions at that context score 10 in every true world, so it carries no
decision power by itself; it shows only that product-family error is real.""",
r"""On 256 preselected exact contexts,
rational witnesses certify strictly positive KL at 15, and at one the infimum is
known exactly and not attained, $\log 3-\tfrac43\log 2\approx0.174416$ nats
\task{M19}. Both legal actions there score 10 in every true world, so it carries
no decision power by itself; it shows only that product-family error is real."""))

# ---- Sect 4: the N17 explanation
SUBS.append((
r"""This explains an earlier null. A numerically fitted posterior-KL product
projection had zero one-step regret on all 224 contexts \task{N17}, in all three
bands of true action-value spread (110 contexts above 10 points, 86 between 5
and 10, 28 at or below 5). Since that projection matches the marginals, Result~1
predicts this everywhere except possibly at the nine tie contexts, and there the
projection was not near a tie (its smallest decision margin over the 224 was
$0.618$); its objective lies inside every N19 interval.
\task{N17} was run and verified by an independently written reader within the
project, but has not had a separate external audit; its tight-refit and
rescaling checks ($\theta$ scaled by $0.1$ to $10$, zero sign flips) support
the numerical decisions.""",
r"""This explains an earlier null. A numerically fitted posterior-KL product
projection had zero one-step regret on all 224 contexts \task{N17}, in all three
bands of true action-value spread. Since that projection matches the marginals,
Result~1 predicts exactly that, except possibly at the nine ties -- and there it
was not near a tie (smallest decision margin $0.618$). \task{N17} was verified by
an independently written reader within the project but has had no separate
external audit; its tight-refit and $\theta$-rescaling checks (zero sign flips)
support its numerical decisions."""))

SUBS.append((
r"""\paragraph{Does the benchmark have power?} Two checks say partly, and we report
both. First, a uniform belief over $F$, which is not constrained to the marginals,
\emph{does}
incur regret on the same contexts in three conditions ($\tfrac{100}{317}$,
$\tfrac{4}{47}$, $\tfrac{11}{205}$ reach-weighted points); in \textsf{S2R4n2\_t0}
neither the uniform nor any point-mass belief errs, so that condition has no
power and the load-bearing set is the other 170 contexts \task{N17}. Second, and
more restrictive: only 15 of the 224 contexts contain \emph{any} structural world
in which the inferior action scores more \task{N21}. In the other 209, pointwise
dominance forbids strict reversal under every belief, marginal-consistent or
not; marginals there only decide whether a tie is reachable. The substantive
content of ``0 of 224'' therefore rests on 15 contexts plus the tie analysis.""",
r"""\paragraph{Does the benchmark have power?} Partly, and we report both checks. A
uniform belief over $F$, unconstrained by the marginals, \emph{does} incur regret
on the same contexts in three conditions ($\tfrac{100}{317}$, $\tfrac{4}{47}$,
$\tfrac{11}{205}$ reach-weighted points); in \textsf{S2R4n2\_t0} neither it nor
any point mass errs, so that condition has no power and the load-bearing set is
the other 170 contexts \task{N17}. More restrictively, only 15 of the 224
contexts contain \emph{any} structural world in which the inferior action scores
more \task{N21}; in the other 209 pointwise dominance forbids strict reversal
under every belief, and marginals there only decide whether a tie is reachable.
The substantive content of ``0 of 224'' rests on those 15 plus the tie
analysis."""))

SUBS.append((
r"""with exact primal and dual certificates \task{N21}. A belief with marginal error
strictly below $r$ must strictly prefer the true optimum. The radii split into
77 infinite (pointwise strict dominance: not even a tie is possible), 9 zero
(exactly N19's nine ties) and 138 positive finite, each at most~1. When some
world favours the inferior action, $r$ is the infimum distance to a strict
reversal and need not be attained.""",
r"""with exact primal and dual certificates \task{N21}; a belief with marginal error
strictly below $r$ must strictly prefer the true optimum. The radii split into
77 infinite (pointwise strict dominance), 9 zero (exactly N19's nine ties) and
138 positive finite, each at most~1. Where some world favours the inferior
action, $r$ is an infimum and need not be attained."""))

SUBS.append((
r"""The radii also explain what learned models did on the same contexts. Screening
all 13,440 decisions of 240 frozen learned-belief recipes against the exact
radii (floating marginals with a fixed $10^{-10}$ buffer, not interval
certified), 10,006 decisions are screen-positive and none of them is wrong; all
76 wrong decisions are screen-negative \task{N21}. Wrong marginals cost
decisions here; wrong correlations, at one step, did not.""",
r"""The radii also explain what learned models did here. Screening all 13,440
decisions of 240 frozen learned-belief recipes against the exact radii (floating
marginals with a $10^{-10}$ buffer, not interval certified), 10,006 are
screen-positive and none of those is wrong; all 76 wrong decisions are
screen-negative \task{N21}. At one step, wrong marginals cost decisions and
wrong correlations did not."""))

# ---- Sect 5
SUBS.append((
r"""\paragraph{Exact witnesses.} From the earlier fixed lists of a fusion probe
\task{N11}, a deterministic rule took eight evenly spaced contexts per actor and
condition, 64 in total, frozen before any new value was computed \task{N22}.
These are known, outcome-inspired toy contexts, not fresh draws. For every truly
inferior action $i$ we solve""",
r"""\paragraph{Exact witnesses.} A deterministic rule took eight evenly spaced
contexts per actor and condition, 64 in all, from the earlier fixed lists of a
fusion probe \task{N11}, frozen before any new value was computed \task{N22}.
These are known, outcome-inspired toy contexts, not fresh draws. For every truly
inferior action $i$ we solve"""))

SUBS.append((
r"""Three contexts admit a strict inferior winner, giving four action witnesses
(Table~\ref{tab:boundary}, top). All 25 maximum-margin LPs carry exact
primal--dual certificates with zero gap: 4 strict inferior winners, 9 top ties
and 12 cases where the inferior action cannot even reach the top. Every witness
belief has exactly zero marginal mismatch against the true posterior and strictly,
uniquely prefers a truly inferior card. The witnesses may put mass on structural
worlds outside the reaching support; they are adversarial marginal-consistent
beliefs, not a second correct posterior, and not members of the product family.""",
r"""Three contexts admit a strict inferior winner, giving four action witnesses
(Table~\ref{tab:boundary}, top). All 25 maximum-margin LPs carry exact
primal--dual certificates with zero gap: 4 strict inferior winners, 9 top ties
and 12 cases where the inferior action cannot reach the top. Every witness has
exactly zero marginal mismatch against the true posterior and strictly, uniquely
prefers a truly inferior card. Witnesses may put mass outside the reaching
support; they are adversarial marginal-consistent beliefs, not a second correct
posterior, and not members of the product family."""))

SUBS.append((
r"""N22 establishes existence of marginal-consistent wrong beliefs under this
continuation. It does not show that the \emph{product} belief fails there, that
any network represents such beliefs, or that a correlation-aware model plays
better. Different context sets are used at one and three cards, so no causal
effect of horizon is claimed.

\paragraph{Why marginals can stop sufficing.} A simple sufficient condition for
marginals to pin an action contrast is that the contrast be additive over
(card, holder) pairs on the support: if $d=c_0\mathbf 1+M^\top\lambda$ then
$q\cdot d=c_0+\lambda\cdot\mu$ for every $q\in\Pi$. A later private choice
naturally makes a card's payoff depend on \emph{combinations}, for instance on
whether one opponent holds two particular cards and can therefore win a later
trick, and such joint events are not fixed by first-order marginals. We offer
this only as intuition. We have not characterized which contexts satisfy the
condition, and the boundary is located by exact computation on fixed contexts,
not by a theorem.""",
r"""N22 establishes existence of marginal-consistent wrong beliefs under this
continuation. It does not show that the \emph{product} belief fails there, that
any network represents such beliefs, or that a correlation-aware model plays
better. Different context sets are used at one and three cards, so no causal
effect of horizon is claimed. Mechanically, marginals pin a contrast whenever it
is additive over (card, holder) pairs on the support -- if
$d=c_0\mathbf 1+M^\top\lambda$ then $q\cdot d=c_0+\lambda\cdot\mu$ on all of
$\Pi$ -- and a later private choice makes payoffs depend on \emph{combinations},
such as one opponent holding two particular cards. We offer that as intuition
only: the boundary is located by exact computation, not by a theorem."""))

SUBS.append((
r"""\paragraph{Result 4 (certified product decisions on the 64).} All 19
decision-relevant contexts are certified: $p^\star$ excludes every truly inferior
action (smallest slack $0.1441$, reproduced with an independent 400-bit
fixed-point implementation). The 19 are not equally informative: at 5,
$p^\star=P$ and the result is trivial; 2 have constant contrasts; 8 are weak
dominance; 6 are substantive mixed-sign cases with $p^\star\ne P$. A fixed
reconstruction sequence fell back to $P$ itself at 13 of 64 contexts, all of
them contexts where $p^\star=P$. So N22's adversarial beliefs and N25's ideal
product belief are both correct statements about the same contexts: some
marginal-consistent beliefs fail, the maximum-entropy one does not.

\paragraph{A broader set of keys.} To ask whether the ideal product belief can
fail at all, we selected 256 further keys from the same \textsf{S3R4n3} corpus
\task{N27}: 16 per actor per condition in each of a screen and a confirmation
stage, drawn uniformly without replacement from eligible keys (all three hero
cards, at least two legal actions, reach at least 2) after excluding every key evaluated in earlier payoff experiments. Selection was frozen before any payoff. Only the key identifiers
are fresh; the corpus, chance deals and own hands are shared with earlier work.""",
r"""\paragraph{Result 4 (certified product decisions on the 64).} All 19
decision-relevant contexts are certified: $p^\star$ excludes every truly inferior
action (smallest slack $0.1441$, reproduced with an independent 400-bit
fixed-point implementation). They are not equally informative: at 5 of them
$p^\star=P$ and the result is trivial, 2 have constant contrasts, 8 are weak
dominance, and 6 are substantive mixed-sign cases with $p^\star\ne P$. A fixed
reconstruction sequence fell back to $P$ at 13 of the 64, all of them contexts
where $p^\star=P$. So N22 and N25 are both correct about the same contexts: some
marginal-consistent beliefs fail, the maximum-entropy one does not.

\paragraph{A broader set of keys.} To ask whether $p^\star$ can fail at all, we
selected 256 further keys from the same \textsf{S3R4n3} corpus \task{N27}: 16
per actor per condition in each of a screen and a confirmation stage, drawn
uniformly without replacement from eligible keys (all three hero cards, at least
two legal actions, reach at least 2) after excluding every key used in earlier
payoff experiments, and frozen before any payoff. Only the identifiers are
fresh; the corpus, chance deals and own hands are shared with earlier work."""))

SUBS.append((
r"""numerical fit chooses wrongly on exactly the same 3. In each, the ideal decision
is fully determined, so the regrets $\tfrac{70}{67}$, $\tfrac{10}{29}$ and
$\tfrac{20}{59}$ are exact (Table~\ref{tab:boundary}, bottom). All three are
no-trump with the hero leading on a bid of~0; two occur in the screen and one
in the confirmation stage, and trump has none in either. In keys 2296 and 2699,
actions 0 and 1 have identical payoff columns. The smallest certificate slack
over all keys is $0.0466$ (key 2296). All 40 solver failures, 117 residual
flags and 44 ambiguous margins are retained; none affects a certificate.

These three are existence results on a fixed toy subset. ``3 of 103'' is not an
error rate for any wider population, and the two stages replicate existence,
not frequency. A certified inferior ideal preference does not imply that every
product belief must act wrongly: a product belief trained for decisions could
distort its marginals deliberately.""",
r"""numerical fit chooses wrongly on exactly the same 3, and in each the ideal
decision is fully determined, so the regrets $\tfrac{70}{67}$, $\tfrac{10}{29}$
and $\tfrac{20}{59}$ are exact (Table~\ref{tab:boundary}, bottom). All three are
no-trump with the hero leading on a bid of~0, two in the screen and one in the
confirmation; trump has none in either stage. The smallest certificate slack is
$0.0466$. All 40 solver failures, 117 residual flags and 44 ambiguous margins
are retained, and none affects a certificate.

These are existence results on a fixed toy subset: ``3 of 103'' is not an error
rate for any wider population, and the two stages replicate existence, not
frequency. Nor does a certified inferior ideal preference imply that every
product belief must act wrongly -- one trained for decisions could distort its
marginals deliberately."""))

# ---- Sect 6: unary tilt
SUBS.append((
r"""\paragraph{Unary tilt.} Stay inside the product family and tilt the potentials
along a predeclared direction toward posterior worlds that favour the optimum.
This changes the marginals. It succeeds on 2296 at $\beta=\tfrac14$ (marginal
error about $0.067$, posterior KL \emph{increase} over $\beta=0$ about
$0.072$, absolute KL $1.8748$) and on 2699 at $\beta=2$ (about $0.577$; KL
increase about $4.74$, absolute $7.2867$). For 233 the predeclared direction is
undefined, because no posterior world strictly favours the optimum, so its grid
was not run. That is a scope failure of the route, not of the family: a post hoc
tilt toward an off-posterior world does repair 233. Of the protocol's planned 24
product records, 16 ran. Repaired decisions are correct for the whole tied set
of true optima; the optimum is unique only in 233.""",
r"""\paragraph{Unary tilt.} Stay inside the product family and tilt the potentials
along a predeclared direction toward posterior worlds that favour the optimum,
which changes the marginals. It succeeds on 2296 at $\beta=\tfrac14$ (marginal
error about $0.067$, posterior KL \emph{increase} about $0.072$) and on 2699 at
$\beta=2$ (about $0.577$; KL increase about $4.74$). For 233 the predeclared
direction is undefined, because no posterior world strictly favours the optimum,
so its grid was not run -- a scope failure of the route, not of the family,
since a post hoc tilt toward an off-posterior world does repair it. Of 24
planned product records, 16 ran. Repaired decisions are correct for the whole
tied set of true optima, which is a singleton only in 233."""))

# ---- Sect 7: the downstream catalogue
SUBS.append((
r"""\paragraph{Learned beliefs on the exact benchmark.} A structured joint belief
objective beat a marginal one on held-out KL, $-0.01704725$
$[-0.02449983,-0.00959466]$ nats ($n=5$ paired optimizer seeds, $t_{95}$, df~4;
a known, previously inspected hand benchmark) \task{N9}. Bridged to exact
one-step regret on the 1,375 contexts, the primary joint-minus-marginal
difference was exactly $0$ in all five seed pairs, a degenerate $[0,0]$
interval that is not an equivalence claim; in that cell all 60
decision-relevant contexts were decided optimally by both arms \task{N12}.

\paragraph{Learned beliefs at full size.} On 52-card synthetic data a learned
four-holder belief improved true-holder log-loss over a 256-particle resampled
bid-informed sampler, $-0.048316$ $[-0.053126,-0.043506]$ ($n=3{,}520$
confirmation rounds, paired 95\%) \task{N1}. External review revised the reading:
that baseline is a degenerate finite sampler, and post hoc high-budget replays
no longer detect an advantage, so the result is an amortization observation, not
evidence that the network beats bid-informed inference.

\paragraph{Privileged-teacher students.} Three attempts to distil privileged
late-play information did not produce a better player. In \task{N3}, all eight
selected ensembles were action-identical to the TA+ baseline, so their 4,000
paired game blocks are identities, not sampling intervals. In \task{N10}, all
ten fits selected zero residual weight, so no games ran: a scope failure, not a
zero effect; 171 of 240 rejected candidates did change actions, and none
had a positive mean score against the baseline on the (reused) validation set. In \task{N14}, the predeclared primary pair failed its
activation gate and no games ran; the hard-label objective changed 56.3\% of 768
fixture actions and, on an independent held group, was worse than baseline,
$-0.343750$ $[-0.455822,-0.231678]$ points per context ($n=3{,}072$ contexts in
96 strata, paired 95\%), while the other objectives barely acted. A separate
exact certificate shows why per-world teachers can mislead: in one 14-world
context every card is perfect-information optimal, yet a decoder that breaks
that tie toward the lower card loses $\tfrac{20}{7}$ conditional points against
the private optimum (the best tie loses 0) \task{M17}.

\paragraph{Belief in search at equal particle count.} Full-game PIMC with $K=16$
worlds against three TA opponents found no detected gain from a learned search
target: $-0.553$ $[-1.803,0.696]$ and $-0.773$ $[-1.923,0.377]$ points per game
($n=300$ paired games per stage, equal-seat 95\%) \task{N4}. \emph{N4 is pending
external review.} Equal $K$ is not equal compute: a later pilot indicated that at
equal proposal count the bid-informed reference arm used substantially more
sampler time than the learned arm \task{N18}, so N4's design was not neutral.

\paragraph{Matching compute.} Three predeclared attempts to match per-decision
sampler cost between the bid-informed reference (B) and a corrected learned
proposal (C) followed (Table~\ref{tab:compute}). Wall-clock matching failed its
gates twice \task{N23,N26}. Process-CPU matching passed both its gates
\task{N28}; on this host \texttt{process\_time} advances in $\tfrac{1}{64}$\,s, so
the 0.100\,s pilot is about seven ticks, the pilot (equal across arms by
construction) is about half of each decision's cost, and the main-phase-only
CPU ratios, $1.070$ $[0.815,1.326]$ and $1.082$ $[0.906,1.259]$, would fail the
interval rule. N28 is CPU-matched, not wall-matched. None of these three ran a
policy game.""",
r"""\paragraph{Learned beliefs.} On the exact benchmark a structured joint belief
objective beat a marginal one on held-out KL, $-0.01704725$
$[-0.02449983,-0.00959466]$ nats ($n=5$ paired optimizer seeds, $t_{95}$, df~4,
on a known previously inspected hand benchmark) \task{N9}; bridged to exact
one-step regret on the 1,375 contexts the primary joint-minus-marginal
difference was exactly $0$ in all five seed pairs, a degenerate $[0,0]$ interval
that is not an equivalence claim, with all 60 decision-relevant contexts decided
optimally by both arms \task{N12}. At full size, a learned four-holder belief
improved true-holder log-loss over a 256-particle resampled bid-informed
sampler, $-0.048316$ $[-0.053126,-0.043506]$ ($n=3{,}520$ confirmation rounds,
paired 95\%) \task{N1}; external review revised that reading, since the baseline
is a degenerate finite sampler and post hoc high-budget replays no longer detect
an advantage, leaving an amortization observation rather than evidence against
bid-informed inference.

\paragraph{Privileged-teacher students.} Three attempts to distil privileged
late-play information produced no better player. All eight selected ensembles of
\task{N3} were action-identical to the TA+ baseline, so their 4,000 paired game
blocks are identities, not sampling intervals. All ten fits of \task{N10}
selected zero residual weight, so no games ran -- a scope failure, not a zero
effect; 171 of 240 rejected candidates did change actions and none scored
positively against the baseline on the reused validation set. In \task{N14} the
predeclared primary pair failed its activation gate and no games ran; its
hard-label objective changed 56.3\% of 768 fixture actions and was worse than
baseline on an independent held group, $-0.343750$ $[-0.455822,-0.231678]$
points per context ($n=3{,}072$ contexts in 96 strata, paired 95\%), while the
other objectives barely acted. An exact certificate shows why per-world teachers
can mislead: in one 14-world context every card is perfect-information optimal,
yet a decoder breaking that tie toward the lower card loses $\tfrac{20}{7}$
conditional points against the private optimum, where the best tie loses 0
\task{M17}.

\paragraph{Belief in search, and matching compute.} Full-game PIMC with $K=16$
worlds against three TA opponents found no detected gain from a learned search
target: $-0.553$ $[-1.803,0.696]$ and $-0.773$ $[-1.923,0.377]$ points per game
($n=300$ paired games per stage, equal-seat 95\%) \task{N4}, which is pending
external review. Equal $K$ is not equal compute: at equal proposal count the
bid-informed reference used substantially more sampler time than the learned arm
\task{N18}, so that design was not neutral. Three predeclared attempts to match
per-decision sampler cost between the bid-informed reference (B) and a corrected
learned proposal (C) followed (Table~\ref{tab:compute}). Wall-clock matching
failed its gates twice \task{N23,N26}; process-CPU matching passed both
\task{N28}, though on this host \texttt{process\_time} advances in
$\tfrac{1}{64}$\,s, the 0.100\,s pilot is about seven ticks, that pilot is about
half of each decision's cost, and the main-phase-only ratios $1.070$
$[0.815,1.326]$ and $1.082$ $[0.906,1.259]$ would fail the interval rule. N28 is
CPU-matched, not wall-matched, and none of the three ran a policy game."""))

# ---- Sect 10: Conclusion
SUBS.append((
r"""In exactly solvable reduced versions of Judgement, belief accuracy buys
decisions only up to a boundary that we can locate. At one step the card-holder
marginals identify the decision on every decision-relevant context we have,
with a sharp edge at a single radius-zero context. With further private choices
under a fixed continuation, beliefs with exactly correct marginals can strictly
choose worse cards, and in three further no-trump keys the ideal
maximum-entropy product belief itself does. A marginal-preserving correlation
repair exists in all three cases, though a predeclared grid found a genuine
mixture in only one.

Whether any deployable belief can exploit the boundary is a separate question,
and our evidence says not yet. At equal CPU a learned proposal gives no
replicated gain in full games, and matched learners on the boundary keys
themselves carry 5--10 times the regret the ideal product belief does, mostly
because an amortized model stays far from its own family's per-key optimum. The
boundary is exact and locatable; it is also, at present, well inside the noise
floor of a trained model. Closing that gap, and asking whether any of this
survives at full size, are open.""",
r"""In exactly solvable reduced versions of Judgement, belief accuracy buys
decisions only up to a boundary we can locate. At one step the card-holder
marginals identify the decision at every decision-relevant context we have, with
a sharp edge at a single radius-zero context. With further private choices under
a fixed continuation, beliefs with exactly correct marginals can strictly choose
worse cards, and at three further no-trump keys the ideal maximum-entropy
product belief itself does; a marginal-preserving correlation repair exists in
all three, though a predeclared grid found a genuine mixture in only one.

Whether a deployable belief can exploit that boundary is a separate question,
and our evidence says not yet: at equal CPU a learned proposal gives no
replicated gain in full games, and matched learners on the boundary keys carry
5--10 times the ideal belief's regret, mostly because an amortized model stays
far from its own family's per-key optimum. The boundary is exact and locatable,
and also well inside the error of a trained model. Closing that gap, and asking
whether any of this survives at full size, are open."""))

missing = []
for a, b in SUBS:
    if a not in s:
        missing.append(a.splitlines()[0][:70])
    else:
        s = s.replace(a, b, 1)
if missing:
    print("NOT FOUND:")
    for m in missing:
        print("  ", m)
    sys.exit(1)
import os
tmp = str(P) + ".newtmp"
with open(tmp, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
os.replace(tmp, str(P))
print("words", before, "->", len(s.split()), "saved", before - len(s.split()))
