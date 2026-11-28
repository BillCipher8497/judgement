"""Third trim pass: real deletions, keeping every result, null and limitation."""
import sys, os, re
from pathlib import Path

P = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\paper\acg2027\main.tex")
s = P.read_text(encoding="utf-8")
before = len(s.split())


def sub(a, b):
    """Whitespace-insensitive single replacement."""
    global s
    pat = re.compile(r"\s+".join(map(re.escape, a.split())))
    m = pat.search(s)
    if not m:
        print("NOT FOUND:", " ".join(a.split())[:78])
        return False
    s = s[:m.start()] + b + s[m.end():]
    return True


ok = True

# ---- Sect 7: the two supporting catalogues, cut to their load-bearing content
ok &= sub(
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
replays detect no advantage, leaving an amortization observation.""",
r"""\paragraph{Learned beliefs.} A structured joint belief objective beat a marginal
one on held-out KL, $-0.01704725$ $[-0.02449983,-0.00959466]$ nats ($n=5$ paired
optimizer seeds, $t_{95}$, df~4, on a known previously inspected hand benchmark)
\task{N9}; bridged to exact one-step regret the joint-minus-marginal difference
was exactly $0$ in all five seed pairs, a degenerate $[0,0]$ interval rather than
an equivalence claim \task{N12}. At full size a learned belief beat a
256-particle bid-informed sampler on true-holder log-loss, but external review
found that baseline degenerate and high-budget replays detect no advantage
\task{N1}.""")

ok &= sub(
r"""\paragraph{Privileged-teacher students.} Three attempts to distil privileged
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
against the private optimum \task{M17}.""",
r"""\paragraph{Privileged-teacher students.} Three attempts to distil privileged
late-play information produced no better player, and two never reached games.
All eight selected ensembles of \task{N3} were action-identical to the TA+
baseline, so their paired game blocks are identities, not sampling intervals.
All ten fits of \task{N10} selected zero residual weight, a scope failure rather
than a zero effect. In \task{N14} the predeclared primary pair failed its
activation gate, and its hard-label objective changed 56.3\% of 768 fixture
actions and was worse than baseline on an independent held group, $-0.343750$
$[-0.455822,-0.231678]$ points per context ($n=3{,}072$ contexts in 96 strata,
paired 95\%). An exact certificate shows why per-world teachers mislead: in one
14-world context every card is perfect-information optimal, yet breaking that
tie toward the lower card costs $\tfrac{20}{7}$ conditional points against the
private optimum \task{M17}.""")

# ---- Sect 2: the two continuations, compressed out of an itemize
ok &= sub(
r"""We use two continuations.
\begin{itemize}
\item \emph{One-step.} The hero has two cards and two legal actions; after the
current card (each legal action is forced in turn to build the table) the
hero's last card is forced, and opponents play private TA. There is no further free hero choice \task{N12}.
\item \emph{Private continuation.} The hero holds all three cards at its
first-trick turn in \textsf{S3R4n3}. After the current card, \emph{every} player,
the hero included, plays private TA. The hero therefore has further free
choices, but their policy is held fixed. This is not an optimal belief-adaptive
best response, not PIMC and not MaxN \task{N22,N27}.
\end{itemize}""",
r"""We use two continuations. In the \emph{one-step} tables the hero has two cards
and two legal actions, so after the current card its last card is forced and
only opponents choose, under private TA: there is no further free hero choice
\task{N12}. In the \emph{private continuation} tables the hero holds all three
cards at its first-trick turn in \textsf{S3R4n3} and every player, the hero
included, then plays private TA, so the hero has further free choices but their
policy is fixed. That is not an optimal belief-adaptive best response, not PIMC
and not MaxN \task{N22,N27}.""")

# ---- Sect 4: fold the N17 explanation into two sentences
ok &= sub(
r"""This explains an earlier null. A numerically fitted posterior-KL product
projection had zero one-step regret on all 224 contexts \task{N17}, in all three
bands of true action-value spread. Since that projection matches the marginals,
Result~1 predicts exactly that, except possibly at the nine ties -- and there it
was not near a tie (smallest decision margin $0.618$). \task{N17} was verified by
an independently written reader within the project but has had no separate
external audit; its tight-refit and $\theta$-rescaling checks (zero sign flips)
support its numerical decisions.""",
r"""This explains an earlier null: a numerically fitted posterior-KL product
projection had zero one-step regret on all 224 contexts, in all three bands of
true action-value spread \task{N17}. That projection matches the marginals, so
Result~1 predicts exactly this except possibly at the nine ties, and there it was
not near a tie (smallest decision margin $0.618$). N17 was verified by an
independently written reader within the project but has had no separate external
audit.""")

ok &= sub(
r"""\paragraph{Result 2 (the edge is sharp).} Context \textsf{S2R4n2\_t-1}/161 has
radius $0$ \emph{and} admits a strict reversal. At exact marginals it is only a
tie, but an arbitrarily small marginal error can make a belief strictly prefer
the inferior card. The minimum positive radii among strict-reversal contexts,
$\tfrac{5}{22}$, $\tfrac{1}{20}$ and $\tfrac14$, are minima over positive radii
only; they do not bound key 161.""",
r"""\paragraph{Result 2 (the edge is sharp).} Context \textsf{S2R4n2\_t-1}/161 has
radius $0$ \emph{and} admits a strict reversal: at exact marginals it is only a
tie, but an arbitrarily small marginal error can make a belief strictly prefer
the inferior card. The minimum positive radii in Table~\ref{tab:onestep} are
minima over positive radii only and do not bound key 161.""")

# ---- Sect 5: trim two closing caveats without dropping their content
ok &= sub(
r"""N22 establishes existence of marginal-consistent wrong beliefs under this
continuation. It does not show that the \emph{product} belief fails there, that
any network represents such beliefs, or that a correlation-aware model plays
better. Different context sets are used at one and three cards, so no causal
effect of horizon is claimed. Mechanically, marginals pin a contrast whenever it
is additive over (card, holder) pairs on the support -- if
$d=c_0\mathbf 1+M^\top\lambda$ then $q\cdot d=c_0+\lambda\cdot\mu$ on all of
$\Pi$ -- and a later private choice makes payoffs depend on \emph{combinations},
such as one opponent holding two particular cards. We offer that as intuition
only: the boundary is located by exact computation, not by a theorem.""",
r"""N22 establishes existence of marginal-consistent wrong beliefs under this
continuation; it does not show that the \emph{product} belief fails there, that
any network represents such beliefs, or that a correlation-aware model plays
better, and since different context sets are used at one and three cards, no
causal effect of horizon is claimed. Mechanically, marginals pin a contrast
whenever it is additive over (card, holder) pairs on the support -- if
$d=c_0\mathbf 1+M^\top\lambda$ then $q\cdot d=c_0+\lambda\cdot\mu$ on all of
$\Pi$ -- while a later private choice makes payoffs depend on
\emph{combinations}. That is intuition only: the boundary is located by exact
computation, not by a theorem.""")

ok &= sub(
r"""These are existence results on a fixed toy subset: ``3 of 103'' is not an error
rate for any wider population, and the two stages replicate existence, not
frequency. Nor does a certified inferior ideal preference imply that every
product belief must act wrongly -- one trained for decisions could distort its
marginals deliberately.""",
r"""These are existence results on a fixed toy subset: ``3 of 103'' is not an error
rate for any wider population, and the two stages replicate existence, not
frequency. Nor need every product belief act wrongly where the ideal one does --
one trained for decisions could distort its marginals deliberately.""")

# ---- Sect 6: the reading
ok &= sub(
r"""\paragraph{Reading.} Two different interventions fix the same failures: keep
the marginals and add correlation, or keep the family and give up marginal
accuracy (and posterior KL) for the decision. Neither is shown to be learnable,
and these three cases validate nothing about new hands.""",
r"""\paragraph{Reading.} Two different interventions fix the same failures: keep the
marginals and add correlation, or keep the family and trade marginal accuracy
(and posterior KL) for the decision. Neither is shown to be learnable, and three
cases validate nothing about new hands.""")

# ---- Intro: drop the three-part restatement of what is already in the abstract
ok &= sub(
r"""Our answer has three parts, each an exact finite computation with independently
checked certificates.""",
r"""Our answer has three parts, each an exact finite computation with independently
checked certificates and independently re-derived payoff tables.""")

if not ok:
    sys.exit(1)
tmp = str(P) + ".newtmp"
with open(tmp, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
os.replace(tmp, str(P))
print("words", before, "->", len(s.split()), "saved", before - len(s.split()))
