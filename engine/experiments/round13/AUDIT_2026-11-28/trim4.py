"""Fourth pass: the structural cut. Section 7's two supporting catalogues become one
short paragraph, and the compute-matching table becomes prose. Every null keeps a
clause and its artifact tag; nothing is dropped silently."""
import sys, os, re
from pathlib import Path

P = Path(r"C:\Users\Arvin\OneDrive\Desktop\Judgement Research\engine\paper\acg2027\main.tex")
s = P.read_text(encoding="utf-8")
before = len(s.split())


def cut(a, b):
    global s
    pat = re.compile(r"\s+".join(map(re.escape, a.split())), re.S)
    m = pat.search(s)
    if not m:
        print("NOT FOUND:", " ".join(a.split())[:80])
        return False
    s = s[:m.start()] + b + s[m.end():]
    return True


ok = True

# --- the two supporting catalogues -> one paragraph
ok &= cut(
r"""\paragraph{Learned beliefs.} A structured joint belief objective beat a marginal
one on held-out KL, $-0.01704725$ $[-0.02449983,-0.00959466]$ nats ($n=5$ paired
optimizer seeds, $t_{95}$, df~4, on a known previously inspected hand benchmark)
\task{N9}; bridged to exact one-step regret the joint-minus-marginal difference
was exactly $0$ in all five seed pairs, a degenerate $[0,0]$ interval rather than
an equivalence claim \task{N12}. At full size a learned belief beat a
256-particle bid-informed sampler on true-holder log-loss, but external review
found that baseline degenerate and high-budget replays detect no advantage
\task{N1}.

\paragraph{Privileged-teacher students.} Three attempts to distil privileged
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
private optimum \task{M17}.""",
r"""\paragraph{Learned and privileged beliefs.} A structured joint belief objective
beat a marginal one on held-out KL, $-0.01704725$ $[-0.02449983,-0.00959466]$
nats ($n=5$ paired optimizer seeds, $t_{95}$, df~4, on a known previously
inspected hand benchmark) \task{N9}, yet bridged to exact one-step regret the
joint-minus-marginal difference was exactly $0$ in all five seed pairs -- a
degenerate $[0,0]$ interval, not an equivalence claim \task{N12}. At full size a
learned belief beat a 256-particle bid-informed sampler on true-holder log-loss,
but external review found that baseline degenerate and high-budget replays
detect no advantage \task{N1}. Three attempts to distil privileged late-play
information produced no better player and two never reached games: all eight
selected ensembles of \task{N3} were action-identical to the TA+ baseline, so
their paired game blocks are identities rather than sampling intervals; all ten
fits of \task{N10} selected zero residual weight, a scope failure rather than a
zero effect; and in \task{N14} the predeclared primary pair failed its
activation gate, with its hard-label objective changing 56.3\% of 768 fixture
actions and scoring $-0.343750$ $[-0.455822,-0.231678]$ points per context
against baseline on an independent held group ($n=3{,}072$ contexts in 96
strata, paired 95\%). An exact certificate shows why per-world teachers mislead:
in one 14-world context every card is perfect-information optimal, yet breaking
that tie toward the lower card costs $\tfrac{20}{7}$ conditional points against
the private optimum \task{M17}.""")

# --- the compute-matching table -> prose
ok &= cut(
r"""\begin{table}[t]
\caption{Compute-matching history for belief-in-search: C/B per-decision
sampler-cost ratio with paired source-game $t_{95}$ intervals. Each gate used a
predeclared window fixed in its protocol. N26 required both stages to pass. No
policy games were run in any row.}
\label{tab:compute}
\centering
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lllll@{}}
\toprule
task & clock & stage & C/B [95\% CI], $n$ & gate \\
\midrule
N23 & wall & validation & $0.657\ [0.353,0.961]$, 8 & fail \\
N26 & wall & calibration & $1.136\ [0.939,1.333]$, 8 & fail \\
N26 & wall & validation & $1.068\ [0.965,1.172]$, 16 & pass (both needed) \\
N28 & CPU & calibration & $1.033\ [0.924,1.141]$, 8 & pass \\
N28 & CPU & validation & $1.033\ [0.947,1.119]$, 16 & pass \\
\bottomrule
\end{tabular}
\end{table}

""", "")

ok &= cut(
r"""Equal $K$ is not equal compute -- at equal proposal count the
bid-informed reference used substantially more sampler time \task{N18} -- so
three predeclared attempts to match per-decision sampler cost followed
(Table~\ref{tab:compute}). Wall-clock matching failed twice \task{N23,N26};
process-CPU matching passed both gates \task{N28}, though on this host
\texttt{process\_time} advances in $\tfrac{1}{64}$\,s, the pilot is about half of
each decision's cost, and the main-phase-only ratios $1.070$ $[0.815,1.326]$ and
$1.082$ $[0.906,1.259]$ would fail the interval rule. N28 is CPU-matched, not
wall-matched, and none of the three ran a policy game.""",
r"""Equal $K$ is not equal compute -- at equal proposal count the bid-informed
reference used substantially more sampler time \task{N18} -- so three
predeclared attempts to match the per-decision C/B sampler-cost ratio followed,
each against a window fixed in its own protocol. Wall-clock matching failed
twice ($0.657$ $[0.353,0.961]$, $n=8$ \task{N23}; $1.136$ $[0.939,1.333]$,
$n=8$ at calibration \task{N26}, whose validation stage passed at $1.068$
$[0.965,1.172]$, $n=16$, but which required both). Process CPU passed both gates
($1.033$ $[0.924,1.141]$, $n=8$; $1.033$ $[0.947,1.119]$, $n=16$; paired
source-game $t_{95}$) \task{N28} -- though on this host \texttt{process\_time}
advances in $\tfrac{1}{64}$\,s, the pilot is about half of each decision's cost,
and the main-phase-only ratios $1.070$ $[0.815,1.326]$ and $1.082$
$[0.906,1.259]$ would fail the interval rule. N28 is CPU-matched, not
wall-matched, and none of the three ran a policy game.""")

# --- Related work: tighten
ok &= cut(
r"""PIMC and its known failure modes, strategy fusion and non-locality, go back to
Frank et al.~\cite{frank98}; Long et al.~\cite{long10} relate PIMC's success to
game-tree properties, and information-set MCTS~\cite{cowling12} changes what is
searched. Our multi-step boundary uses a fixed private continuation precisely so
that it does not conflate belief error with strategy fusion. Solinas et
al.~\cite{solinas23} study history filtering, including MCMC, and evaluate in
Oh Hell, a direct game-specific precedent; a game-specific system proposal also
exists~\cite{parmar15}. Learned belief search~\cite{hu21} and ReBeL~\cite{brown20}
combine learned beliefs or public-belief values with search; ReBeL's guarantees
are for two-player zero-sum games and are not inherited by our four-player
general-sum setting, nor are CFR-family guarantees~\cite{zinkevich07,lanctot09}.
Suphx~\cite{li20} uses privileged ``oracle'' guiding in a multiplayer card game,
and team-maxmin equilibria~\cite{vonstengel97} supply terminology for coincident
payoffs among separate decision-makers.

Training for downstream decisions rather than prediction quality is
established~\cite{donti17,elmachtoub17}, and so is the failure of naive
distillation from privileged experts~\cite{cai24,walsman23}; our privileged
student nulls are instances of the latter, not a new phenomenon. What the exact
testbed adds is a finite, certificate-backed location of where belief accuracy,
in the precise sense of matching first-order holder marginals, stops determining
the decision.""",
r"""PIMC and its failure modes, strategy fusion and non-locality, go back to Frank
et al.~\cite{frank98}; Long et al.~\cite{long10} relate PIMC's success to
game-tree properties and information-set MCTS~\cite{cowling12} changes what is
searched. Our multi-step boundary uses a fixed private continuation precisely so
that it does not conflate belief error with strategy fusion. Solinas et
al.~\cite{solinas23} study history filtering, including MCMC, and evaluate in Oh
Hell, a direct game-specific precedent; a game-specific system proposal also
exists~\cite{parmar15}. Learned belief search~\cite{hu21} and
ReBeL~\cite{brown20} combine learned beliefs or public-belief values with search,
but ReBeL's guarantees are for two-player zero-sum games and are not inherited
by our four-player general-sum setting, nor are CFR-family
guarantees~\cite{zinkevich07,lanctot09}. Suphx~\cite{li20} uses privileged
oracle guiding in a multiplayer card game, and team-maxmin
equilibria~\cite{vonstengel97} supply terminology for coincident payoffs among
separate decision-makers. Training for downstream decisions rather than
prediction quality is established~\cite{donti17,elmachtoub17}, as is the failure
of naive distillation from privileged experts~\cite{cai24,walsman23}, of which
our privileged-student nulls are instances rather than a new phenomenon. What
the exact testbed adds is a finite, certificate-backed location of where belief
accuracy, in the precise sense of matching first-order holder marginals, stops
determining the decision.""")

if not ok:
    sys.exit(1)
tmp = str(P) + ".newtmp"
with open(tmp, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
os.replace(tmp, str(P))
print("words", before, "->", len(s.split()), "saved", before - len(s.split()))
