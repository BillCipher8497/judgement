import sys, os
from pathlib import Path

P = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\paper\acg2027\main.tex")
s = P.read_text(encoding="utf-8")
before = len(s.split())
SUBS = []

# ---------------- Sect 7: compress the supporting catalogue, keeping every null
SUBS.append((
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
CPU-matched, not wall-matched, and none of the three ran a policy game.""",
r"""\paragraph{Learned beliefs.} On the exact benchmark a structured joint belief
objective beat a marginal one on held-out KL, $-0.01704725$
$[-0.02449983,-0.00959466]$ nats ($n=5$ paired optimizer seeds, $t_{95}$, df~4,
on a known previously inspected hand benchmark) \task{N9}; bridged to exact
one-step regret, the primary joint-minus-marginal difference was exactly $0$ in
all five seed pairs -- a degenerate $[0,0]$ interval, not an equivalence claim
-- with all 60 decision-relevant contexts in that cell decided optimally by both
arms \task{N12}. At full size a learned four-holder belief beat a 256-particle
resampled bid-informed sampler on true-holder log-loss, $-0.048316$
$[-0.053126,-0.043506]$ ($n=3{,}520$ confirmation rounds, paired 95\%)
\task{N1}, but external review found the baseline degenerate and high-budget
replays detect no advantage, leaving an amortization observation.

\paragraph{Privileged-teacher students.} Three attempts to distil privileged
late-play information produced no better player, and two never reached games.
All eight selected ensembles of \task{N3} were action-identical to the TA+
baseline, so their 4,000 paired game blocks are identities, not sampling
intervals. All ten fits of \task{N10} selected zero residual weight -- a scope
failure, not a zero effect -- and none of the 171 of 240 rejected candidates
that did change actions scored positively on the reused validation set. In
\task{N14} the predeclared primary pair failed its activation gate; its
hard-label objective changed 56.3\% of 768 fixture actions and was worse than
baseline on an independent held group, $-0.343750$ $[-0.455822,-0.231678]$
points per context ($n=3{,}072$ contexts in 96 strata, paired 95\%), while the
other objectives barely acted. An exact certificate shows why per-world teachers
mislead: in one 14-world context every card is perfect-information optimal, yet
breaking that tie toward the lower card costs $\tfrac{20}{7}$ conditional points
against the private optimum \task{M17}.

\paragraph{Belief in search, and matching compute.} Full-game PIMC with $K=16$
worlds against three TA opponents found no detected gain from a learned search
target: $-0.553$ $[-1.803,0.696]$ and $-0.773$ $[-1.923,0.377]$ points per game
($n=300$ paired games per stage, equal-seat 95\%) \task{N4}, which is pending
external review. Equal $K$ is not equal compute -- at equal proposal count the
bid-informed reference used substantially more sampler time \task{N18} -- so
three predeclared attempts to match per-decision sampler cost followed
(Table~\ref{tab:compute}). Wall-clock matching failed twice \task{N23,N26};
process-CPU matching passed both gates \task{N28}, though on this host
\texttt{process\_time} advances in $\tfrac{1}{64}$\,s, the pilot is about half of
each decision's cost, and the main-phase-only ratios $1.070$ $[0.815,1.326]$ and
$1.082$ $[0.906,1.259]$ would fail the interval rule. N28 is CPU-matched, not
wall-matched, and none of the three ran a policy game."""))

# N30 design recital
SUBS.append((
r"""\paragraph{Equal-CPU policy games.} With N28's controller, the following design
was fixed and committed before any draw \task{N30}. The hero sits in seat
$g \bmod 4$ against three TA opponents over the full 25-round ladder, with a
fixed fitted bidder for every seat. It searches only on non-forced decisions
with at most three cards in no-trump rounds of original size at least three,
by PIMC MaxN over $K=16$ resampled worlds, and plays TA+ elsewhere, so the arms
are identical outside searched decisions. A discarded pilot draws batches of 16
proposals until 0.100\,s of process CPU and an independent main stream draws the
same batch count. The arms are B (uniform proposals, weight $L$, the
bid-likelihood), C (frozen learned proposal $q$, weight $L/q$, same target) and
P (proposal $q$, weight 1, learned target). The primary contrast is C$-$B hero
score over a screen and a confirmation stage of 300 paired three-arm blocks
each, with a four-seat stratified Welch $t_{95}$ interval; ``better'' requires
both stage intervals above 0, ``worse'' both below, and otherwise there is no
replicated difference (not an equivalence). The contrast counts as CPU-matched
at game level only if the per-game C/B CPU ratio has mean in $[0.90,1.10]$ and
its whole interval in $[0.80,1.20]$.
\textbf{Result.} All 600 blocks completed, with zero pilot-cap hits in all
1{,}800 games, and both the implementing and the external reader recomputed
every game and every one of the 13{,}690 per-decision records without finding an
inconsistency. The contrast is CPU-matched at game level in both stages (C/B
$1.021$ $[1.010, 1.033]$ and $1.021$ $[1.009, 1.032]$, $n=300$ paired games,
$t_{95}$; the gate applies to the whole per-decision sampler cost, pilot
included, and the main phase alone runs at $1.050$ and $1.044$). The primary
C$-$B is $-0.297$ $[-0.851, +0.258]$ on the screen and $-0.560$
$[-1.119, -0.0006]$ on the confirmation (points per game, $n=300$ each,
four-seat stratified Welch $t_{95}$). By the predeclared rule there is
\textbf{no replicated difference}: the learned proposal does not beat the
uniform-proposal bid-likelihood sampler at equal CPU, and its effective sample
size is far lower (mean ESS about 140 against about 530). Among the secondary
contrasts P$-$B does not replicate ($+0.507$ $[+0.005, +1.008]$; $-0.027$
$[-0.535, +0.481]$), while P$-$C is above 0 in both stages ($+0.803$
$[+0.287, +1.319]$; $+0.533$ $[+0.0002, +1.066]$); three secondary contrasts
were tested uncorrected, so we report that as a weak indication only. Both the
confirmation C$-$B upper bound ($-0.0006$) and the confirmation P$-$C lower
bound ($+0.0002$) sit on the knife edge, and neither sign should be leaned on.
Every effect is below 1 point on a hero score near 168, from a handful of
searched decisions per game.""",
r"""\paragraph{Equal-CPU policy games.} With N28's controller, this design was fixed
and committed before any draw \task{N30}. The hero sits in seat $g\bmod4$ against
three TA opponents over the full 25-round ladder, with a fixed fitted bidder for
every seat. It searches by PIMC MaxN over $K=16$ resampled worlds, but only on
non-forced decisions with at most three cards in no-trump rounds of original
size at least three, playing TA+ elsewhere, so the arms are identical outside
searched decisions. A discarded pilot draws batches of 16 proposals until
0.100\,s of process CPU and an independent main stream draws the same batch
count. The arms are B (uniform proposals, weight $L$, the bid-likelihood), C
(frozen learned proposal $q$, weight $L/q$, same target) and P (proposal $q$,
weight 1, learned target). The primary contrast is C$-$B hero score over a
screen and a confirmation stage of 300 paired three-arm blocks each, with a
four-seat stratified Welch $t_{95}$ interval; ``better'' requires both stage
intervals above 0, ``worse'' both below, and otherwise there is no replicated
difference (not an equivalence). It counts as CPU-matched at game level only if
the per-game C/B CPU ratio has mean in $[0.90,1.10]$ and its whole interval in
$[0.80,1.20]$.

\textbf{Result.} All 600 blocks completed with zero pilot-cap hits in all
1{,}800 games, and two independently written readers recomputed every game and
all 13{,}690 per-decision records without finding an inconsistency. The contrast
is CPU-matched at game level in both stages (C/B $1.021$ $[1.010,1.033]$ and
$1.021$ $[1.009,1.032]$, $n=300$ paired games, $t_{95}$; the gate covers the
whole per-decision sampler cost, pilot included, and the main phase alone runs
at $1.050$ and $1.044$). The primary C$-$B is $-0.297$ $[-0.851,+0.258]$ on the
screen and $-0.560$ $[-1.119,-0.0006]$ on the confirmation (points per game,
$n=300$ each, four-seat stratified Welch $t_{95}$), so by the predeclared rule
there is \textbf{no replicated difference}: the learned proposal does not beat
the uniform-proposal bid-likelihood sampler at equal CPU, and its effective
sample size is far lower (mean ESS about 140 against 530). Of the secondary
contrasts P$-$B does not replicate ($+0.507$ $[+0.005,+1.008]$; $-0.027$
$[-0.535,+0.481]$) and P$-$C is above 0 in both stages ($+0.803$
$[+0.287,+1.319]$; $+0.533$ $[+0.0002,+1.066]$), but three secondary contrasts
were tested uncorrected, so that is a weak indication only. The confirmation
C$-$B upper bound ($-0.0006$) and the confirmation P$-$C lower bound
($+0.0002$) both sit on the knife edge, and neither sign should be leaned on.
Every effect is below 1 point on a hero score near 168, from a handful of
searched decisions per game."""))

# ---------------- Sect 4: trim
SUBS.append((
r"""\paragraph{Result 1 (one-step identification).} At none of the 224 contexts does
a marginal-consistent belief strictly prefer the inferior action
(Table~\ref{tab:onestep}). At 215 the winning action is strictly identified by
the marginals; at 212 of those the whole advantage value $P\cdot d$ is pinned
as well (both endpoints equal it), so at three the marginals fix the winner but
correlation still changes the size of the advantage. At the remaining nine the
adversarial endpoint is exactly zero: a marginal-consistent belief can be made
indifferent, and the tie rule then decides. So marginals identify a weak
preference everywhere and a strict preference at 215 of 224.""",
r"""\paragraph{Result 1 (one-step identification).} At none of the 224 contexts does
a marginal-consistent belief strictly prefer the inferior action
(Table~\ref{tab:onestep}). At 215 the winning action is strictly identified by
the marginals, and at 212 of those the advantage value $P\cdot d$ is pinned as
well, so at three the marginals fix the winner while correlation still moves the
size of the advantage. At the remaining nine the adversarial endpoint is exactly
zero, so a marginal-consistent belief can be made indifferent and the tie rule
decides. Marginals identify a weak preference everywhere and a strict preference
at 215 of 224."""))

# ---------------- Sect 5: trim the lemma preamble and Result 5 lead
SUBS.append((
r"""\paragraph{Does the ideal product belief fail too?} On the same 64 contexts it
does not. A numerical product oracle fitted to the exact moments decodes zero
true regret on all 19 decision-relevant contexts under two predeclared
procedures \task{N24}; per procedure there are 16 solver-status failures, 24
moment residuals above $10^{-8}$ and 6 ambiguous margins, and 11 of the 19
relevant contexts carry a flag. Every ambiguous near-tie involves only truly
optimal actions. To move from numerics to a guarantee we use a finite
certificate \task{N25}:""",
r"""\paragraph{Does the ideal product belief fail too?} On the same 64 contexts it
does not. A numerical product oracle fitted to the exact moments decodes zero
true regret on all 19 decision-relevant contexts under two predeclared
procedures \task{N24}; per procedure there are 16 solver-status failures, 24
moment residuals above $10^{-8}$ and 6 ambiguous margins, 11 of the 19 relevant
contexts carry a flag, and every ambiguous near-tie involves only truly optimal
actions. To move from numerics to a guarantee we use a finite certificate
\task{N25}:"""))

SUBS.append((
r"""The argument uses two stated assumptions: action values linear in the belief
over a fixed payoff table, and the Pythagorean identity~\cite{csiszar75}
$\KL(P\|Q_\theta)=\KL(P\|p^\star)+\KL(p^\star\|Q_\theta)$ that makes $p^\star$ the
closure of the posterior-KL projection. Exact rational feasibility and directed
exp/log enclosures make each inequality checkable without rounded square roots.""",
r"""It assumes action values linear in the belief over a fixed payoff table and the
Pythagorean identity~\cite{csiszar75}
$\KL(P\|Q_\theta)=\KL(P\|p^\star)+\KL(p^\star\|Q_\theta)$, which makes $p^\star$
the closure of the posterior-KL projection. Exact rational feasibility and
directed exp/log enclosures keep every inequality checkable without rounded
square roots."""))

SUBS.append((
r"""Result~1 depends on the hero having no further choice. We now give the hero all
three cards at its first-trick turn in \textsf{S3R4n3} and let every later move,
the hero's included, follow private TA (Sect.~\ref{sec:game}). Action values
remain linear in the belief over this \emph{fixed} payoff table; that linearity
is what every argument below relies on, and a belief-adaptive continuation would
break it.""",
r"""Result~1 depends on the hero having no further choice. We now give the hero all
three cards at its first-trick turn in \textsf{S3R4n3} and let every later move,
the hero's included, follow private TA (Sect.~\ref{sec:game}). Action values stay
linear in the belief over this \emph{fixed} payoff table, which is what every
argument below relies on and what a belief-adaptive continuation would break."""))

# ---------------- Sect 2: contexts paragraph
SUBS.append((
r"""\paragraph{Contexts and exact posteriors.} A \emph{context} $k$ is a hero's own
hand together with the public history (bids and cards played) at a hero
decision. Let $F_k$ be the \emph{structural} worlds: all allocations of the
unseen cards to the other holders consistent with their remaining hand sizes.
Let $R_k \subseteq F_k$ be the worlds that actually reach $k$ under the fixed
policies. Because chance is uniform and the policies are deterministic, the true
posterior $P_k$ is uniform on $R_k$; this finite identity was proved and
externally checked earlier in the project \task{M16}. The posterior supports
were enumerated in full from the complete deal set \task{N2}.""",
r"""\paragraph{Contexts and exact posteriors.} A \emph{context} $k$ is a hero's own
hand plus the public history (bids and cards played) at a hero decision. Let
$F_k$ be the \emph{structural} worlds, all allocations of the unseen cards to the
other holders consistent with their remaining hand sizes, and $R_k\subseteq F_k$
those that actually reach $k$ under the fixed policies. Because chance is uniform
and the policies deterministic, the true posterior $P_k$ is uniform on $R_k$, a
finite identity proved and externally checked earlier \task{M16}; the supports
were enumerated in full from the complete deal set \task{N2}."""))

# ---------------- Intro: drop one enumerated-list restatement
SUBS.append((
r"""We then place these results beside the downstream evidence: learned belief
models, privileged-teacher students and compute-matched belief-in-search
experiments, most of which are nulls or scope failures (Sect.~\ref{sec:down}).
A predeclared equal-CPU policy-game experiment finds no replicated gain from the
learned proposal \task{N30}, and matched learners at the boundary itself show
that current learning error is 5--10 times the effect the boundary creates
\task{N31}.""",
r"""We then place these beside the downstream evidence -- learned belief models,
privileged-teacher students and compute-matched belief-in-search experiments,
most of them nulls or scope failures (Sect.~\ref{sec:down}). A predeclared
equal-CPU policy-game experiment finds no replicated gain from the learned
proposal \task{N30}, and matched learners at the boundary itself carry 5--10
times the regret the boundary effect is worth \task{N31}."""))

missing = []
for a, b in SUBS:
    if a not in s:
        missing.append(a.splitlines()[0][:72])
    else:
        s = s.replace(a, b, 1)
if missing:
    print("NOT FOUND:")
    for m in missing:
        print("  ", m)
    sys.exit(1)
tmp = str(P) + ".newtmp"
with open(tmp, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
os.replace(tmp, str(P))
print("words", before, "->", len(s.split()), "saved", before - len(s.split()))
